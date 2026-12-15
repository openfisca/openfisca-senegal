# Copie de socle-socio-fiscal/src/socle/lignage.py : ne pas modifier ici.
"""Lignage par colonne des données externes préparées pour être injectées dans un modèle de microsimulation.

Une préparation lit des données externes (enquête, fichier administratif…), les transforme et produit des fichiers
dont les colonnes alimentent des variables d'un modèle. Chaque colonne produite est déclarée une fois
(:class:`Colonne`) :

- d'où elle vient : l'étape du code qui la calcule et les variables brutes qu'elle lit (``entrees``) ;
- où elle va : les variables du modèle qu'elle alimente (``cibles``, vide si aucun modèle ne la lit) ;
- facultativement, la trace d'un script de départ que la préparation reprend (``reference`` = ``script:ligne``,
  ex. un do-file Stata, avec un ``motif`` de texte attendu à cette ligne pour que la trace ne dérive pas en silence) ;
- son STATUT de vérification contre une sortie de référence (« oracle » : fichier livré par le script de départ,
  agrégat publié…) :

- ``verifiee`` : strictement égale à l'oracle ;
- ``arrondi`` : égale à l'oracle à ``tolerance`` relative près (bruit de la simple précision, ordre de sommation) ;
- ``conditionnelle`` : égale (strictement, ou à ``tolerance`` près) CONDITIONNELLEMENT à des valeurs reprises de
  l'oracle dans le test (``condition`` dit lesquelles) ;
- ``non_verifiee`` : pas de comparaison possible (pas d'oracle, ou donnée manquante : ``note`` dit pourquoi).

Le lignage sert à la fois de documentation (:meth:`Lignage.markdown`, :meth:`Lignage.json`) et de contrat de test :
:meth:`Lignage.comparer` compare un fichier produit à l'oracle colonne par colonne selon le statut déclaré, et les
contrôles (:meth:`Lignage.orphelines`, :meth:`Lignage.verifier_etapes`, :meth:`Lignage.verifier_references`,
:meth:`Lignage.verifier_cibles`) rendent la liste des incohérences (vide si tout va bien).

Le module n'utilise que la bibliothèque standard (pandas seulement dans :meth:`Lignage.comparer`, importé à
l'appel) : un paquet qui ne dépend pas du socle peut en garder une copie (:func:`verifier_copie`).

Les dépendances entre variables ne se déclarent pas : elles se lisent dans le code. Chaque variable (intermédiaire
ou finale) est une fonction marquée :func:`variable` dont les paramètres nomment les variables qu'elle lit ;
:class:`Graphe` construit le graphe depuis les signatures, le calcule (ordre topologique, cache, valeurs imposées) et
sert à l'élaguer (tranche d'une cible), à le lire (couches, réduction transitive, Mermaid, fiche) et à localiser la
première divergence contre un oracle.

Inspiré du lignage d'openfisca-france-entreprises-data (décorateur ``hypothese``, graphe ``lignage.py``), en plus
léger : déclaration en données plutôt que par décorateur ; en plus, statut de vérification, cibles dans le modèle et
trace facultative d'un script de départ.
"""

from __future__ import annotations

import ast
import hashlib
import importlib
import inspect
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

STATUTS = {
    "verifiee": "strictement égale à l'oracle",
    "arrondi": "égale à l'oracle au bruit d'arrondi près",
    "conditionnelle": "égale à l'oracle conditionnellement à des valeurs reprises de l'oracle",
    "non_verifiee": "sans comparaison possible",
}

ENTETE_COPIE = "# Copie de socle-socio-fiscal/src/socle/lignage.py : ne pas modifier ici."


@dataclass(frozen=True)
class Colonne:
    """Une colonne d'un fichier produit.

    ``etape`` : ``"module:fonction"`` qui la calcule. ``entrees`` : variables brutes lues, ``"SOURCE:variable"``
    (``SOURCE`` libre, ex. ``"ESPS.individus"``), ou colonnes produites ailleurs (sans ``:``). ``cibles`` : variables
    du modèle alimentées, ``"modele:variable"``. ``reference`` (facultative) : ``"chemin/du/script.do:ligne"`` du
    script de départ, relatif à sa racine ; ``motif`` : texte présent à cette ligne.
    """

    fichier: str
    nom: str
    etape: str
    statut: str
    reference: str = ""
    motif: str = ""
    entrees: tuple[str, ...] = ()
    cibles: tuple[str, ...] = ()
    tolerance: float | None = None
    condition: str = ""
    note: str = ""

    def __post_init__(self):
        if self.statut not in STATUTS:
            raise ValueError(
                f"{self.nom} : statut inconnu {self.statut!r} (attendu : {sorted(STATUTS)})"
            )
        if self.statut == "arrondi" and not self.tolerance:
            raise ValueError(f"{self.nom} : statut « arrondi » sans tolérance")
        if self.statut == "conditionnelle" and not self.condition:
            raise ValueError(f"{self.nom} : statut « conditionnelle » sans condition")
        if self.statut == "non_verifiee" and not self.note:
            raise ValueError(f"{self.nom} : statut « non_verifiee » sans note")
        if bool(self.reference) != bool(self.motif):
            raise ValueError(f"{self.nom} : reference et motif vont ensemble")


@dataclass
class Lignage:
    colonnes: list[Colonne] = field(default_factory=list)

    def __post_init__(self):
        vues = set()
        for c in self.colonnes:
            if (c.fichier, c.nom) in vues:
                raise ValueError(f"{c.fichier} : colonne {c.nom} déclarée deux fois")
            vues.add((c.fichier, c.nom))

    def fichier(self, fichier):
        return {c.nom: c for c in self.colonnes if c.fichier == fichier}

    def fichiers(self):
        return sorted({c.fichier for c in self.colonnes})

    # --- contrôles (rendent une liste de messages, vide si tout va bien) ---

    def orphelines(self, fichier, colonnes_produites):
        """Colonnes produites sans déclaration, et déclarations sans colonne produite."""
        declarees = set(self.fichier(fichier))
        produites = set(colonnes_produites)
        return [
            f"{fichier} : colonne produite non déclarée : {c}"
            for c in sorted(produites - declarees)
        ] + [
            f"{fichier} : colonne déclarée non produite : {c}"
            for c in sorted(declarees - produites)
        ]

    def verifier_etapes(self):
        """Chaque étape existe, et chaque variable brute déclarée apparaît dans le code de son étape ; si l'étape est
        une :func:`variable`, dans la tranche amont de son nœud (graphe de son module), qui doit en outre être
        exactement celle déclarée."""
        problemes = []
        graphes = {}
        for c in self.colonnes:
            module, _, nom = c.etape.partition(":")
            try:
                fonction = getattr(importlib.import_module(module), nom)
            except (ImportError, AttributeError):
                problemes.append(f"{c.nom} : étape introuvable {c.etape}")
                continue
            if getattr(fonction, "__variable_lignage__", False):
                if module not in graphes:
                    graphes[module] = Graphe(importlib.import_module(module))
                attendues = set(graphes[module].entrees_de(nom))
                declarees = {e.split(":", 1)[1] for e in c.entrees if ":" in e}
                if declarees != attendues:
                    problemes.append(
                        f"{c.nom} : entrées déclarées ≠ tranche amont de {c.etape} "
                        f"(en trop : {sorted(declarees - attendues)}, manquantes : {sorted(attendues - declarees)})"
                    )
                continue
            code = inspect.getsource(fonction)
            for entree in c.entrees:
                if ":" in entree:
                    variable = entree.split(":", 1)[1]
                    if variable not in code:
                        problemes.append(f"{c.nom} : {variable} absente du code de {c.etape}")
        return problemes

    def verifier_references(self, racine):
        """Chaque trace ``script:ligne`` existe et sa ligne contient le motif déclaré."""
        problemes = []
        for c in self.colonnes:
            if not c.reference:
                continue
            chemin, _, ligne = c.reference.rpartition(":")
            fichier = Path(racine) / chemin
            if not fichier.is_file():
                problemes.append(f"{c.nom} : script absent {fichier}")
                continue
            lignes = fichier.read_text(encoding="latin-1").splitlines()
            numero = int(ligne)
            if not (1 <= numero <= len(lignes)) or c.motif not in lignes[numero - 1]:
                trouvees = [i + 1 for i, texte in enumerate(lignes) if c.motif in texte]
                problemes.append(
                    f"{c.nom} : motif {c.motif!r} absent de {c.reference} (présent lignes {trouvees[:5]})"
                )
        return problemes

    def verifier_cibles(self, modele, correspondance):
        """Compare les cibles déclarées pour ``modele`` à la correspondance du modèle ``{colonne: variable}`` (toutes
        fichiers confondus) : variables différentes, colonnes lues par le modèle sans cible déclarée, et l'inverse."""
        declarees = {}
        for c in self.colonnes:
            for cible in c.cibles:
                m, _, variable = cible.partition(":")
                if m == modele:
                    declarees.setdefault(c.nom, set()).add(variable)
        problemes = []
        for colonne in sorted(set(declarees) | set(correspondance)):
            attendue = correspondance.get(colonne)
            declaree = declarees.get(colonne, set())
            if attendue is None:
                problemes.append(
                    f"{colonne} : cible déclarée {sorted(declaree)} absente de la correspondance"
                )
            elif {attendue} != declaree:
                problemes.append(
                    f"{colonne} : cible déclarée {sorted(declaree)}, correspondance {attendue}"
                )
        return problemes

    # --- comparaison à l'oracle ---

    def comparer(self, fichier, attendu, obtenu, cles):
        """Compare ``obtenu`` à ``attendu`` (DataFrames, appariés un à un sur ``cles``) selon le statut déclaré.

        Rend ``{colonne: message}`` pour chaque colonne qui ne tient pas son statut. Les colonnes ``non_verifiee``
        ne sont pas comparées ; les ``conditionnelle`` le sont (le test a fourni les valeurs de la condition).
        """
        import numpy as np

        declarees = self.fichier(fichier)
        a = attendu.set_index(cles)
        o = obtenu.set_index(cles)
        if not (a.index.is_unique and o.index.is_unique):
            return {"(clés)": "clés non uniques"}
        if not a.index.sort_values().equals(o.index.sort_values()):
            return {
                "(clés)": f"clés différentes : {len(a.index.difference(o.index))} seulement attendues, "
                f"{len(o.index.difference(a.index))} seulement obtenues"
            }
        o = o.loc[a.index]
        ecarts = {}
        for nom, c in declarees.items():
            if nom in cles or c.statut == "non_verifiee":
                continue
            if nom not in a.columns or nom not in o.columns:
                ecarts[nom] = "absente de l'oracle ou du fichier produit"
                continue
            x, y = a[nom], o[nom]
            if x.dtype == object or y.dtype == object:
                egal = (x.astype(str) == y.astype(str)) | (x.isna() & y.isna())
            else:
                x, y = x.astype(float), y.astype(float)
                if c.tolerance:
                    egal = np.isclose(x, y, rtol=c.tolerance, atol=0) | (x.isna() & y.isna())
                else:
                    egal = (x == y) | (x.isna() & y.isna())
            if not egal.all():
                ecarts[nom] = f"{int((~egal).sum())} lignes différentes (statut {c.statut})"
        return ecarts

    # --- rendus ---

    def json(self):
        return (
            json.dumps(
                {"statuts": STATUTS, "colonnes": [asdict(c) for c in self.colonnes]},
                indent=2,
                ensure_ascii=False,
            )
            + "\n"
        )

    def markdown(self, titre="Lignage des fichiers produits"):
        lignes = [
            f"# {titre}",
            "",
            "Statuts : " + " ; ".join(f"`{k}` = {v}" for k, v in STATUTS.items()) + ".",
            "",
        ]
        for fichier in self.fichiers():
            colonnes = self.fichier(fichier).values()
            compte = {s: sum(c.statut == s for c in colonnes) for s in STATUTS}
            lignes += [
                f"## {fichier}",
                "",
                ", ".join(f"{s} : {n}" for s, n in compte.items() if n) + ".",
                "",
                "| colonne | statut | entrées | étape | cibles | script de départ | précision |",
                "|---|---|---|---|---|---|---|",
            ]
            for c in colonnes:
                precision = "; ".join(
                    p
                    for p in (
                        f"tolérance relative {c.tolerance:g}" if c.tolerance else "",
                        c.condition,
                        c.note,
                    )
                    if p
                )
                lignes.append(
                    f"| `{c.nom}` | {c.statut} | {', '.join(c.entrees)} | `{c.etape}` | "
                    f"{', '.join(c.cibles) or '(non lue)'} | {c.reference} | {precision} |"
                )
            lignes.append("")
        return "\n".join(lignes)


# --- graphe des variables, dérivé du code ---


def variable(fonction):
    """Décorateur : la fonction calcule la variable qui porte son nom, à partir des variables nommées par ses
    paramètres (style Hamilton / OpenFisca). Les paramètres munis d'une valeur par défaut sont des constantes, pas des
    dépendances. Une dépendance qu'aucune fonction ne calcule est une ENTRÉE du graphe (variable brute fournie au
    calcul)."""
    fonction.__variable_lignage__ = True
    return fonction


@dataclass(frozen=True)
class Noeud:
    nom: str
    dependances: tuple[str, ...]
    etape: str  # "module:fonction"
    ligne: int  # première ligne de la fonction dans son module


class Graphe:
    """Graphe des variables d'une préparation, construit depuis les signatures des fonctions marquées
    :func:`variable` dans les modules (ou fonctions) donnés.

    Le graphe est la vérité sur les dépendances : on n'en déclare aucune à la main. Il sert à calculer
    (:meth:`calculer`, ordre topologique avec cache), à élaguer (:meth:`amont`, :meth:`aval`), à lire
    (:meth:`couches`, :meth:`reduction_transitive`, :meth:`mermaid`, :meth:`fiche`) et à déboguer contre un oracle
    (:meth:`premieres_divergences`). Il ne réordonne aucun calcul : chaque fonction garde son propre ordre
    d'opérations (important en simple précision, où l'addition n'est pas associative).
    """

    def __init__(self, *sources):
        self.noeuds = {}
        self.fonctions = {}
        for source in sources:
            if inspect.ismodule(source):
                membres = [
                    f
                    for f in vars(source).values()
                    if getattr(f, "__variable_lignage__", False) and f.__module__ == source.__name__
                ]
            else:
                membres = [source]
            for f in membres:
                nom = f.__name__
                if nom in self.noeuds:
                    raise ValueError(f"variable {nom} définie deux fois")
                dependances = tuple(
                    p.name
                    for p in inspect.signature(f).parameters.values()
                    if p.default is inspect.Parameter.empty
                    and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)
                )
                ligne = inspect.getsourcelines(f)[1]
                self.noeuds[nom] = Noeud(
                    nom, dependances, f"{f.__module__}:{f.__qualname__}", ligne
                )
                self.fonctions[nom] = f
        self.ordre()  # refuse les cycles dès la construction

    def entrees(self):
        """Variables lues mais calculées par aucune fonction (dans l'ordre de première lecture)."""
        vues = {}
        for n in self.noeuds.values():
            for d in n.dependances:
                if d not in self.noeuds:
                    vues.setdefault(d, None)
        return list(vues)

    def entrees_de(self, nom, sans=()):
        """Entrées du graphe dont dépend ``nom`` (sa tranche amont), dans l'ordre de :meth:`entrees`. ``sans`` : voir
        :meth:`amont`."""
        amont = self.amont([nom], sans)
        return [e for e in self.entrees() if e in amont]

    def dependants(self, nom):
        return [n.nom for n in self.noeuds.values() if nom in n.dependances]

    def ordre(self, cibles=None):
        """Variables calculées nécessaires aux ``cibles`` (toutes par défaut), dans un ordre où chacune suit ses
        dépendances. Ordre déterministe : profondeur d'abord, dans l'ordre des paramètres puis des définitions."""
        cibles = list(self.noeuds) if cibles is None else list(cibles)
        etat, sortie = {}, []

        def visiter(nom, chemin):
            if nom not in self.noeuds or etat.get(nom) == "fait":
                return
            if etat.get(nom) == "en_cours":
                raise ValueError("cycle : " + " -> ".join(chemin + [nom]))
            etat[nom] = "en_cours"
            for d in self.noeuds[nom].dependances:
                visiter(d, chemin + [nom])
            etat[nom] = "fait"
            sortie.append(nom)

        for c in cibles:
            if c not in self.noeuds and c not in self.entrees():
                raise KeyError(f"variable inconnue : {c}")
            visiter(c, [])
        return sortie

    def calculer(self, cibles, entrees, cache=None):
        """Calcule les ``cibles``. ``entrees`` : objet indexable par nom (dict, DataFrame…) qui fournit les entrées
        du graphe. ``cache`` : valeurs déjà connues, calculées ou imposées (ex. une valeur reprise de l'oracle pour
        isoler une étape) ; il est complété en place et rendu : il contient toutes les variables intermédiaires."""
        cache = {} if cache is None else cache
        for nom in self.ordre(cibles):
            if nom in cache:
                continue
            arguments = []
            for d in self.noeuds[nom].dependances:
                if d in cache:
                    arguments.append(cache[d])
                elif d in self.noeuds:  # pragma: no cover - garanti par l'ordre
                    raise RuntimeError(f"{d} non calculée avant {nom}")
                else:
                    try:
                        cache[d] = entrees[d]
                    except KeyError:
                        raise KeyError(f"entrée {d} (lue par {nom}) non fournie") from None
                    arguments.append(cache[d])
            cache[nom] = self.fonctions[nom](*arguments)
        for c in cibles:
            if c not in cache:
                cache[c] = entrees[c]
        return cache

    def amont(self, cibles, sans=()):
        """Tout ce dont dépendent les ``cibles`` (elles comprises), entrées comprises : la tranche à relire pour
        comprendre une cible. ``sans`` : variables écartées de la VUE avec tout ce qu'elles seules apportent (ex. un
        nœud technique qui fixe l'ordre des lignes) ; le calcul et le lignage déclaré, eux, gardent tout."""
        vues, pile = set(), list(cibles)
        while pile:
            nom = pile.pop()
            if nom in vues or nom in sans:
                continue
            vues.add(nom)
            if nom in self.noeuds:
                pile.extend(self.noeuds[nom].dependances)
        return vues

    def aval(self, noms):
        """Tout ce qui dépend des ``noms`` (eux compris) : ce qu'un changement peut toucher."""
        vues, pile = set(), list(noms)
        while pile:
            nom = pile.pop()
            if nom not in vues:
                vues.add(nom)
                pile.extend(self.dependants(nom))
        return vues

    def couches(self):
        """``{variable: rang}`` : 0 pour une entrée, sinon 1 + le rang maximal de ses dépendances."""
        rang = {e: 0 for e in self.entrees()}
        for nom in self.ordre():
            rang[nom] = 1 + max((rang[d] for d in self.noeuds[nom].dependances), default=-1)
        return rang

    def aretes(self, cibles=None, sans=()):
        garder = self.amont(cibles if cibles is not None else list(self.noeuds), sans)
        return [(d, n.nom) for n in self.noeuds.values() if n.nom in garder for d in n.dependances if d in garder]

    def reduction_transitive(self, cibles=None, sans=()):
        """Arêtes sans celles qu'un autre chemin implique (``a -> c`` retirée si ``a -> b -> c``) : vue compacte. Les
        lectures d'une entrée sont toutes gardées (ce qu'une fonction lit dans les données brutes ne se cache pas)."""
        garder = []
        for d, nom in self.aretes(cibles, sans):
            if d not in self.noeuds:
                garder.append((d, nom))
                continue
            autres = [e for e in self.noeuds[nom].dependances if e != d]
            if not any(d in self.amont([e], sans) for e in autres):
                garder.append((d, nom))
        return garder

    def contracter_chaines(self, aretes, garder=()):
        """Arêtes ``(source, intermediaires, destination)`` où chaque chaîne de variables calculées à une seule arête
        entrante et une seule sortante est repliée (``a -> b -> c -> d`` devient ``(a, (b, c), d)``). Les entrées et
        les variables ``garder`` (ex. les cibles) ne sont jamais repliées."""
        sortantes, entrantes = {}, {}
        for d, n in aretes:
            sortantes.setdefault(d, []).append(n)
            entrantes.setdefault(n, []).append(d)

        def repliable(n):
            return (
                n in self.noeuds
                and n not in garder
                and len(entrantes.get(n, [])) == 1
                and len(sortantes.get(n, [])) == 1
            )

        sortie = []
        for d, n in aretes:
            if repliable(d):
                continue  # arête interne d'une chaîne : émise depuis le début de la chaîne
            milieu = []
            while repliable(n):
                milieu.append(n)
                n = sortantes[n][0]
            sortie.append((d, tuple(milieu), n))
        return sortie

    def mermaid(self, cibles=None, compact=True, sans=(), contracter=False, garder=()):
        """Diagramme Mermaid du graphe (de la tranche des ``cibles``), réduit transitivement si ``compact``, sans les
        variables ``sans`` (voir :meth:`amont`) ; chaînes repliées dans le libellé des arêtes si ``contracter`` (voir
        :meth:`contracter_chaines` ; les ``cibles`` et les variables ``garder``, ex. les colonnes produites, restent
        visibles)."""
        aretes = self.reduction_transitive(cibles, sans) if compact else self.aretes(cibles, sans)
        lignes = ["flowchart LR"]
        for e in sorted({d for d, _ in aretes} - set(self.noeuds)):
            lignes.append(f"  {e}[/{e}/]")
        if contracter:
            chaines = self.contracter_chaines(aretes, garder=set(cibles or ()) | set(garder))
            lignes += [
                f"  {d} -->|{', '.join(milieu)}| {n}" if milieu else f"  {d} --> {n}" for d, milieu, n in chaines
            ]
        else:
            lignes += [f"  {d} --> {n}" for d, n in aretes]
        return "\n".join(lignes) + "\n"

    def fiche(self, nom, sans=()):
        """Texte court sur une variable : étape, dépendances, dépendants, entrées brutes de sa tranche (hors
        ``sans``, signalées : voir :meth:`amont`)."""
        if nom not in self.noeuds:
            return f"{nom} : entrée ; lue par {', '.join(self.dependants(nom))}"
        n = self.noeuds[nom]
        brutes = sorted(self.amont([nom], sans) - set(self.noeuds))
        ecartees = [s for s in sans if s in self.amont([nom]) and s != nom]
        return (
            f"{nom} ({n.etape}, ligne {n.ligne})\n"
            f"  dépend de : {', '.join(n.dependances) or '-'}\n"
            f"  lue par : {', '.join(self.dependants(nom)) or '-'}\n"
            f"  entrées brutes : {', '.join(brutes) or '-'}"
            + (f"\n  hors vue : {', '.join(ecartees)} (et ce qu'elles seules apportent)" if ecartees else "")
        )

    def expliquer(self, valeurs, nom, ligne, sans=()):
        """Provenance de ``nom`` pour une ligne : chaque variable de sa tranche (entrées puis calculées, dans l'ordre
        de calcul) avec sa valeur à l'étiquette ``ligne``. ``valeurs`` : cache rendu par :meth:`calculer`. Les
        valeurs non indexées par ligne (tables entières, scalaires) sont signalées sans être affichées. ``sans`` :
        voir :meth:`amont`."""
        tranche = self.amont([nom], sans)
        noms = [e for e in self.entrees() if e in tranche] + [n for n in self.ordre([nom]) if n in tranche]
        rang = self.couches()
        lignes = []
        for n in noms:
            valeur = valeurs.get(n, "(non calculée)")
            index = getattr(valeur, "index", None)
            if index is not None and getattr(valeur, "ndim", 2) == 1 and ligne in index:
                valeur = valeur[ligne]
                valeur = valeur.item() if hasattr(valeur, "item") else valeur  # scalaire numpy
            elif index is not None:
                valeur = f"(table {type(valeur).__name__})"
            sorte = (
                "entrée" if n not in self.noeuds else f"<- {', '.join(self.noeuds[n].dependances)}"
            )
            lignes.append(f"{'  ' * rang[n]}{n} = {valeur!r}  [{sorte}]")
        return "\n".join(lignes)

    def premieres_divergences(self, valeurs, oracle, egal):
        """Variables qui diffèrent de l'``oracle`` alors qu'aucune variable comparée de leur amont ne diffère : c'est
        là que naît l'écart. ``valeurs`` et ``oracle`` : ``{nom: valeur}`` ; seules les variables présentes des deux
        côtés sont comparées ; ``egal(a, b)`` dit si deux valeurs concordent."""
        comparees = [n for n in list(self.entrees()) + self.ordre() if n in valeurs and n in oracle]
        divergentes = {n for n in comparees if not egal(valeurs[n], oracle[n])}
        return [
            n for n in comparees if n in divergentes and not (self.amont([n]) - {n}) & divergentes
        ]


def empreinte_module():
    """Empreinte du code de ce module (sert à :func:`verifier_copie`)."""
    return _empreinte(Path(__file__).read_text(encoding="utf-8"))


def _empreinte(texte):
    """Empreinte de l'arbre syntaxique : insensible à la mise en forme (le formateur du paquet qui garde une copie
    peut avoir une autre longueur de ligne) et aux commentaires (dont l'en-tête de copie)."""
    return hashlib.sha256(ast.dump(ast.parse(texte)).encode()).hexdigest()


def verifier_copie(chemin):
    """Vrai si ``chemin`` est une copie conforme de ce module, à la mise en forme et aux commentaires près."""
    return _empreinte(Path(chemin).read_text(encoding="utf-8")) == empreinte_module()


def main(argv=None):
    import argparse

    parser = argparse.ArgumentParser(prog="socle-lignage")
    sous = parser.add_subparsers(dest="commande", required=True)
    p = sous.add_parser(
        "copie", help="Vérifie qu'une copie du module (dans un paquet) est conforme"
    )
    p.add_argument("chemins", nargs="+", type=Path)
    args = parser.parse_args(argv)
    ecarts = [str(c) for c in args.chemins if not verifier_copie(c)]
    for c in ecarts:
        print(f"copie non conforme : {c}")
    raise SystemExit(1 if ecarts else 0)


if __name__ == "__main__":
    main()
