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
            raise ValueError(f"{self.nom} : statut inconnu {self.statut!r} (attendu : {sorted(STATUTS)})")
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
        return [f"{fichier} : colonne produite non déclarée : {c}" for c in sorted(produites - declarees)] + [
            f"{fichier} : colonne déclarée non produite : {c}" for c in sorted(declarees - produites)
        ]

    def verifier_etapes(self):
        """Chaque étape existe, et chaque variable brute déclarée apparaît dans le code de son étape."""
        problemes = []
        for c in self.colonnes:
            module, _, nom = c.etape.partition(":")
            try:
                fonction = getattr(importlib.import_module(module), nom)
            except (ImportError, AttributeError):
                problemes.append(f"{c.nom} : étape introuvable {c.etape}")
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
                problemes.append(f"{c.nom} : motif {c.motif!r} absent de {c.reference} (présent lignes {trouvees[:5]})")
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
                problemes.append(f"{colonne} : cible déclarée {sorted(declaree)} absente de la correspondance")
            elif {attendue} != declaree:
                problemes.append(f"{colonne} : cible déclarée {sorted(declaree)}, correspondance {attendue}")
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
    p = sous.add_parser("copie", help="Vérifie qu'une copie du module (dans un paquet) est conforme")
    p.add_argument("chemins", nargs="+", type=Path)
    args = parser.parse_args(argv)
    ecarts = [str(c) for c in args.chemins if not verifier_copie(c)]
    for c in ecarts:
        print(f"copie non conforme : {c}")
    raise SystemExit(1 if ecarts else 0)


if __name__ == "__main__":
    main()
