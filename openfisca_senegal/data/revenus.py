"""Revenus harmonisés et covariables par individu, ESPS 2011.

Réplique de ``03-prepare-data-sen/3b-gen-inc-data.do`` (projet TaxIneq, AFD, 2020), qui produit
``TaxeIneq_inc_harm_SEN.dta``. Entrées : les fichiers bruts de l'ESPS 2011 (ANSD) et la consommation produite par
:mod:`openfisca_senegal.data.consommation` (loyer imputé, consommation totale du ménage).

Les blocs commentés du do-file (détail des transferts versés, suppression des transferts intra-ménage, graphiques)
et les variables calculées mais non gardées (nombre d'enfants à charge, revenus BNC…) ne sont pas repris : ils n'ont
pas d'effet sur le fichier produit. Codes d'enquête : :mod:`openfisca_senegal.data.esps_2011`.

Chaque variable, intermédiaire ou produite, est une fonction marquée ``@variable`` dont les paramètres nomment les
variables qu'elle lit ; le graphe (``GRAPHE``) en est dérivé et sert à calculer, relire et déboguer :
``python -m openfisca_senegal.data graphe|fiche|expliquer``. L'ordre des lignes du fichier produit (``ordre_lignes``,
fixé par les fusions du do-file) est explicite : la correction des valeurs aberrantes en dépend au dernier bit près.
"""

import sys

import numpy as np
import pandas as pd

from openfisca_senegal.data._lignage import Graphe, variable
from openfisca_senegal.data._stata import chaine, corriger_aberrants, f32, le, lt, rowtotal
from openfisca_senegal.data.consommation import PRODUIT_LOYER_IMPUTE
from openfisca_senegal.data.esps_2011 import (
    BRANCHES_AGRICOLES,
    EXPEDITEUR_ETAT,
    EXPEDITEURS_ORGANISATIONS,
    EXPEDITEURS_PERSONNES,
    FICHIER_INDIVIDUS,
    FICHIER_MENAGES,
    PROFESSIONS_LIBERALES,
    Branche,
    Classe,
    Etablissement,
    LienParente,
    ModePaiement,
    Periodicite,
    Profession,
    ResidenceExpediteur,
    ResidenceParent,
    SituationMatrimoniale,
    TypeEntreprise,
)
from openfisca_senegal.data.esps_2011 import (
    CategorieSocioprofessionnelle as Csp,
)
from openfisca_senegal.data.esps_2011 import (
    SourceRevenuHorsEmploi as Source,
)

SEUIL_ABERRANTS = 4
AGE_ACTIF_MIN, AGE_ACTIF_MAX = 15, 98
REVENU_HORS_EMPLOI_PLAFOND = 1e7  # au-delà : remplacé par la moyenne

# Covariables : codes produits et leurs étiquettes (label define du do-file), écrites dans le .dta produit.
SECTEUR_PUBLIC, SECTEUR_PRIVE = 1, 2
FORMEL, INFORMEL = 1, 2
CALAGE_AGRICULTURE, CALAGE_INDUSTRIE, CALAGE_SERVICE = 1, 2, 3
ACTIF_AGRICOLE, SALARIE_FORMEL, SALARIE_INFORMEL, INDEPENDANT = 1, 2, 3, 4
CGU_COMMERCE_PRODUCTION_A, CGU_COMMERCE_PRODUCTION_B, CGU_SERVICES = 1, 2, 3
MARIE, CELIBATAIRE, VEUF_DIVORCE, NON_CONCERNE = 1, 2, 3, 4
MATERNELLE, PRIMAIRE, SECONDAIRE, SUPERIEUR = 1, 2, 3, 4
ECOLE_PUBLIQUE, ECOLE_PRIVEE = 1, 2
NON_CADRE, CADRE = 1, 2

ETIQUETTES = {
    "cov_i_secteur_publique_prive": {SECTEUR_PUBLIC: "public", SECTEUR_PRIVE: "prive"},
    "cov_i_secteur_formel_informel": {FORMEL: "formel", INFORMEL: "informel"},
    "cov_i_secteur_calage": {
        CALAGE_AGRICULTURE: "agriculture",
        CALAGE_INDUSTRIE: "industrie",
        CALAGE_SERVICE: "service",
    },
    "cov_i_lien_cm": {
        1: "Chef du menage",
        2: "Conjoint du CM",
        3: "Enfant du chef/conjoint du CM",
        4: "Pere/mere du CM/conjoint du CM",
        5: "Autre parent du CM/conjoint du CM",
        6: "Autres personnes non apparentees",
        7: "Domestique",
    },
    "cov_i_secteur_activite": {
        ACTIF_AGRICOLE: "Actif agricole",
        SALARIE_FORMEL: "Salarie/dependant formel",
        SALARIE_INFORMEL: "Salarie/dependant informel",
        INDEPENDANT: "Independant",
    },
    "cov_i_categorie_CGU": {
        CGU_COMMERCE_PRODUCTION_A: "CGU comm/prod A",
        CGU_COMMERCE_PRODUCTION_B: "CGU comm/prod B",
        CGU_SERVICES: "CGU service",
    },
    "cov_m_urbain_rural": {1: "urbain", 2: "rural"},
    "cov_i_statut_matrimonial": {
        MARIE: "Marie",
        CELIBATAIRE: "Celibataire",
        VEUF_DIVORCE: "Veuf, Divorce",
        NON_CONCERNE: "Non concerne",
    },
    "cov_i_classe_frequente": {
        MATERNELLE: "Maternelle",
        PRIMAIRE: "Primaire",
        SECONDAIRE: "Secondaire",
        SUPERIEUR: "Superieur",
    },
    "cov_i_type_ecole": {ECOLE_PUBLIQUE: "public", ECOLE_PRIVEE: "prive"},
    "cov_i_sexe": {1: "homme", 2: "femme"},
    "cov_i_cadre": {NON_CADRE: "non-cadre", CADRE: "cadre"},
}

# Secteur détaillé (« sect » du do-file).
SECT_AGRICOLE = 1
SECT_SALARIE_FORMEL = 2
SECT_SALARIE_INFORMEL = 3
SECT_CGU_COMMERCE_A = 4  # commerce/production de produits agro-alimentaires
SECT_CGU_COMMERCE_B = 5  # commerce/production d'autres produits
SECT_CGU_SERVICES = 6
SECT_PROFESSION_LIBERALE = 7
SECTS_INDEPENDANTS = [SECT_CGU_COMMERCE_A, SECT_CGU_COMMERCE_B, SECT_CGU_SERVICES, SECT_PROFESSION_LIBERALE]


# --- Outils (pas des variables) ---


def vide(index):
    return pd.Series(np.nan, index=index)


def entre(x, bas, haut):
    """bas <= x <= haut, faux si x manque."""
    return (x >= bas) & le(x, haut)


def recoder(serie, correspondances):
    """``recode`` de Stata : les valeurs non citées sont recopiées."""
    sortie = serie.copy()
    for valeur, condition in correspondances:
        sortie[condition] = valeur
    return sortie


def corriger_individus(serie, a07b, a08, numpers, corrections):
    """Corrections ponctuelles du do-file : ``corrections`` = [(a07b, a08, numpers, diviseur)]."""
    sortie = serie.copy()
    for menage, grappe, membre, diviseur in corrections:
        cible = (a07b == menage) & (a08 == grappe) & (numpers == membre)
        sortie.loc[cible] = f32(sortie[cible] / diviseur)
    return sortie


def au_menage(a07b, a08, menage_a07b, menage_a08, valeurs):
    """Valeur du ménage (``valeurs``, alignée sur le fichier ménage) recopiée à chacun de ses membres."""
    table = pd.DataFrame({"a07b": menage_a07b, "a08": menage_a08, "_valeur": valeurs})
    individus = pd.DataFrame({"a07b": a07b, "a08": a08})
    return pd.Series(individus.merge(table, on=["a07b", "a08"], how="left")._valeur.values, index=a07b.index)


def corriger(serie, ordre_lignes, simple_precision=True):
    """Correction des valeurs aberrantes, sur les lignes dans l'ordre du fichier produit (la moyenne en dépend au
    dernier bit près), puis arrondi en simple précision (montants de revenus)."""
    corrigee = corriger_aberrants(serie.loc[ordre_lignes], SEUIL_ABERRANTS)
    return f32(corrigee) if simple_precision else corrigee


# --- Entrées corrigées et identité ---
# Entrées brutes (paramètres qu'aucune fonction ne calcule) : variables du fichier individus (b3, e12, ftr2…),
# variables du fichier ménage préfixées ``menage_`` (``menage_P2``, ``menage_I8`` : groupes P2_*, I8_*) et la table
# ``consommation`` (produit de :mod:`consommation`).


@variable
def age(b3):
    return b3


@variable
def transfert_recu(ftr2, a07b, a08, numpers):
    """ftr2 : transfert reçu, un montant saisi avec un zéro de trop corrigé."""
    return corriger_individus(ftr2, a07b, a08, numpers, [(771, 2, 12, 10)])


@variable
def source_hors_emploi(fr1, age):
    """fr1 : source du revenu hors emploi ; moins de 10 ans : non concerné."""
    sortie = fr1.copy()
    sortie.loc[lt(age, 10)] = Source.NON_CONCERNE
    return sortie


@variable
def revenu_activite(e11a, a07b, a08, numpers):
    """e11a (revenu mensuel de l'activité principale) × 12, après les corrections ponctuelles du do-file."""
    corrections = [(277, 11, 2, 100), (291, 11, 2, 10), (310, 10, 1, 10), (680, 2, 2, 10)]
    return f32(corriger_individus(e11a, a07b, a08, numpers, corrections) * 12).fillna(0)


@variable
def hh_id(a07b, a08):
    return chaine(a07b) + "0" + chaine(a08)


@variable
def pers_id(hh_id, numpers):
    return hh_id + "0" + chaine(numpers)


@variable
def ordre_lignes(a07b, a08, hh_id, menage_a07b, menage_a08, consommation):
    """Étiquettes des individus dans l'ordre du fichier produit : celui que donnent les fusions du do-file (ménages,
    puis loyer imputé, qui trie par hh_id)."""
    cles = pd.DataFrame({"a07b": a07b, "a08": a08, "hh_id": hh_id, "_ligne": a07b.index})
    cles = cles.merge(pd.DataFrame({"a07b": menage_a07b, "a08": menage_a08}), on=["a07b", "a08"], how="inner")
    loyer = consommation.loc[consommation.prod_id == PRODUIT_LOYER_IMPUTE, ["hh_id"]]
    cles = cles.merge(loyer, on="hh_id", how="outer")
    if cles._ligne.isna().any():
        raise ValueError("loyer imputé d'un ménage sans individu : ligne sans personne")
    return pd.Index(cles._ligne.astype(a07b.index.dtype))


@variable
def pond_i(poids3_a):
    return poids3_a


@variable
def cov_m_region(reg):
    return reg


@variable
def cov_i_age(age):
    return age


@variable
def cov_i_sexe(b2):
    return b2


def _numero_parent(a07b, a08, numpers, numero, b9, b11):
    """Numéro de membre de la personne quand elle est désignée comme parent (``numero`` = b10 ou b12) d'un membre
    dont un parent vit dans le ménage."""
    un_parent_present = (b9 == ResidenceParent.DANS_LE_MENAGE) | (b11 == ResidenceParent.DANS_LE_MENAGE)
    retenus = numero.notna() & un_parent_present
    parents = pd.DataFrame({"a07b": a07b, "a08": a08, "numpers": numero})[retenus].drop_duplicates()
    parents["_numero"] = parents.numpers
    individus = pd.DataFrame({"a07b": a07b, "a08": a08, "numpers": numpers})
    resultat = individus.merge(parents, on=["a07b", "a08", "numpers"], how="left")
    return pd.Series(resultat._numero.values, index=a07b.index)


@variable
def cov_i_no_pere(a07b, a08, numpers, b10, b9, b11):
    return _numero_parent(a07b, a08, numpers, b10, b9, b11)


@variable
def cov_i_no_mere(a07b, a08, numpers, b12, b9, b11):
    return _numero_parent(a07b, a08, numpers, b12, b9, b11)


# --- Activité : statut, secteur, formalité ---


@variable
def age_actif(age):
    return entre(age, AGE_ACTIF_MIN, AGE_ACTIF_MAX)


@variable
def profession_liberale(e19):
    return e19.isin(PROFESSIONS_LIBERALES)


@variable
def statut_emploi(e12, e10, age_actif):
    """1 salarié, 2 indépendant (e12 : catégorie socioprofessionnelle ; e10 : mode de paiement)."""
    salarie_csp = le(e12, Csp.MANOEUVRE) | e12.isin([Csp.AIDE_FAMILIAL, Csp.APPRENTI])
    statut = vide(e12.index)
    statut[(salarie_csp | (e10 == ModePaiement.SALAIRE)) & age_actif] = 1
    statut[e12.isin([Csp.EMPLOYEUR, Csp.COMPTE_PROPRE]) & age_actif] = 2
    return statut


@variable
def salarie(statut_emploi):
    return statut_emploi == 1


@variable
def independant(statut_emploi):
    return statut_emploi == 2


@variable
def agricole(e20, e19):
    return e20.isin(BRANCHES_AGRICOLES) | entre(e19, Profession.CULTIVATEUR, Profession.MARIN_PECHEUR)


@variable
def public(e18a, e19, e20, agricole, age_actif):
    """1 employeur public, 0 entreprise publique, privée ou ménage (e18a : type d'entreprise ; non agricoles actifs)."""
    non_agricole_actif = ~agricole & age_actif
    sortie = vide(e18a.index)
    employeur_public = (
        (e18a == TypeEntreprise.ADMINISTRATION)
        | (e20 == Branche.ADMINISTRATION_PUBLIQUE)
        | (e19 == Profession.AGENT_DE_POLICE)
        | entre(e19, Profession.MILITAIRE, Profession.AUTRE_PERSONNEL_ARMEE_SECURITE)
    )
    sortie[employeur_public & non_agricole_actif] = 1
    sortie[entre(e18a, TypeEntreprise.ENTREPRISE_PUBLIQUE, TypeEntreprise.MENAGE) & non_agricole_actif] = 0
    return sortie


@variable
def affilie(e13_1, e13_2, e13_3, e13_4, e13_5):
    """Affilié à une caisse (IPRES, CSS…)."""
    return pd.concat([e13_1, e13_2, e13_3, e13_4, e13_5], axis=1).eq(1).any(axis=1)


@variable
def cov_i_secteur_publique_prive(salarie, affilie, public):
    sortie = vide(salarie.index)
    sortie[salarie & affilie & (public == 1)] = SECTEUR_PUBLIC
    sortie[salarie & affilie & (public == 0)] = SECTEUR_PRIVE
    return sortie


@variable
def cov_i_secteur_formel_informel(cov_i_secteur_publique_prive, salarie):
    sortie = vide(salarie.index)
    sortie[cov_i_secteur_publique_prive.notna()] = FORMEL
    sortie[cov_i_secteur_publique_prive.isna() & salarie] = INFORMEL
    return sortie


@variable
def branche_alimentaire(e20):
    return e20 == Branche.INDUSTRIES_ALIMENTAIRES


@variable
def branche_autres_produits(e20):
    return (e20 != Branche.INDUSTRIES_ALIMENTAIRES) & le(e20, Branche.COMMERCE_DE_DETAIL)


@variable
def branche_services(e20):
    return (e20 > Branche.COMMERCE_DE_DETAIL) & e20.notna()


@variable
def sect(
    agricole,
    salarie,
    independant,
    cov_i_secteur_formel_informel,
    profession_liberale,
    branche_alimentaire,
    branche_autres_produits,
    branche_services,
    age,
):
    """Secteur détaillé (« sect » du do-file)."""
    formel = cov_i_secteur_formel_informel
    sortie = vide(age.index)
    sortie[~agricole & salarie & (formel == FORMEL)] = SECT_SALARIE_FORMEL
    sortie[~agricole & salarie & (formel == INFORMEL)] = SECT_SALARIE_INFORMEL
    sortie[~agricole & independant & ~profession_liberale & branche_alimentaire] = SECT_CGU_COMMERCE_A
    sortie[~agricole & independant & ~profession_liberale & branche_autres_produits] = SECT_CGU_COMMERCE_B
    sortie[~agricole & independant & ~profession_liberale & branche_services] = SECT_CGU_SERVICES
    sortie[~agricole & independant & profession_liberale] = SECT_PROFESSION_LIBERALE
    sortie[agricole] = SECT_AGRICOLE
    sortie[lt(age, AGE_ACTIF_MIN)] = np.nan
    # « Tous les inclassables sont des indépendants » : codes repris tels quels du do-file (3, 4, 5, décalés d'un
    # cran par rapport aux indépendants classés : question ouverte).
    inclassable = sortie.isna() & formel.isna() & (age > AGE_ACTIF_MIN) & age.notna() & ~profession_liberale
    sortie[inclassable & branche_alimentaire] = SECT_SALARIE_INFORMEL
    sortie[inclassable & branche_autres_produits] = SECT_CGU_COMMERCE_A
    sortie[inclassable & branche_services] = SECT_CGU_COMMERCE_B
    return sortie


@variable
def branche_agregee(e20):
    """recode e20 (1 2 5 = agriculture) (3 4 6/45 = industrie) (0 46/99 = services) ; autres valeurs recopiées."""
    return recoder(
        e20,
        [
            (CALAGE_AGRICULTURE, e20.isin(BRANCHES_AGRICOLES)),
            (CALAGE_INDUSTRIE, e20.isin([3, 4]) | ((e20 >= 6) & (e20 <= Branche.CONSTRUCTION))),
            (
                CALAGE_SERVICE,
                (e20 == Branche.AUTRE) | ((e20 >= 46) & (e20 <= Branche.ORGANISATIONS_EXTRATERRITORIALES)),
            ),
        ],
    )


@variable
def cov_i_secteur_calage(sect, branche_agregee):
    non_agricole_classe = (sect >= SECT_SALARIE_FORMEL) & sect.notna()
    sortie = vide(sect.index)
    sortie[sect == SECT_AGRICOLE] = CALAGE_AGRICULTURE
    sortie[non_agricole_classe & (branche_agregee == CALAGE_INDUSTRIE)] = CALAGE_INDUSTRIE
    sortie[non_agricole_classe & (branche_agregee == CALAGE_SERVICE)] = CALAGE_SERVICE
    return sortie


@variable
def cov_i_secteur_activite(sect):
    sortie = sect.where(sect <= SECT_SALARIE_INFORMEL)
    sortie[sect.isin(SECTS_INDEPENDANTS)] = INDEPENDANT
    return sortie


@variable
def impot_upi(e24i_1, e24i_2):
    """e24i : impôts et taxes de l'unité de production, ramenés à l'année selon la périodicité déclarée."""
    multiplicateurs = {Periodicite.AN: 1, Periodicite.JOUR: 52 * 5, Periodicite.SEMAINE: 52, Periodicite.MOIS: 12}
    annuel = vide(e24i_1.index)
    for periodicite, multiplicateur in multiplicateurs.items():
        annuel = annuel.where(e24i_2 != periodicite, f32(e24i_1 * multiplicateur))
    annuel = annuel.where(annuel != 1e9, f32(annuel / 1e3))  # « correction akim »
    return annuel.fillna(0)


@variable
def contribuable(impot_upi):
    return ((impot_upi > 0) & impot_upi.notna()).astype(float)


@variable
def cov_i_categorie_CGU(cov_i_secteur_activite, sect, contribuable):  # noqa: N802 (nom de la colonne du fichier livré)
    sortie = vide(sect.index)
    for categorie, code_sect in (
        (CGU_COMMERCE_PRODUCTION_A, SECT_CGU_COMMERCE_A),
        (CGU_COMMERCE_PRODUCTION_B, SECT_CGU_COMMERCE_B),
        (CGU_SERVICES, SECT_CGU_SERVICES),
    ):
        sortie[(cov_i_secteur_activite == INDEPENDANT) & (sect == code_sect) & (contribuable == 1)] = categorie
    return sortie


@variable
def cov_i_taxe_Ntaxe(contribuable, cov_i_secteur_activite):  # noqa: N802 (nom de la colonne du fichier livré)
    """« secteur 3 à 6 » : seuls les codes 3 (salarié informel) et 4 (indépendant) existent."""
    concerne = entre(cov_i_secteur_activite, SALARIE_INFORMEL, 6)
    valeurs = np.where((contribuable == 1) & concerne, 1, np.where((contribuable == 0) & concerne, 0, np.nan))
    return pd.Series(valeurs, index=contribuable.index)


# --- Revenus d'activité ---


@variable
def salaires_formels(public, revenu_activite, sect):
    salaires_publics = f32(public * revenu_activite).where(sect == SECT_SALARIE_FORMEL).fillna(0)
    salaires_prives = f32((1 - public) * revenu_activite).where(sect == SECT_SALARIE_FORMEL).fillna(0)
    return rowtotal(salaires_prives, salaires_publics)


@variable
def salaires_informels(revenu_activite, sect):
    return revenu_activite.where(sect == SECT_SALARIE_INFORMEL).fillna(0)


@variable
def revenu_independant(revenu_activite, sect):
    return revenu_activite.where(sect.isin(SECTS_INDEPENDANTS))


@variable
def independants_taxes(revenu_independant, contribuable):
    return revenu_independant.where(contribuable == 1).fillna(0)


@variable
def independants_non_taxes(revenu_independant, contribuable):
    return revenu_independant.where(contribuable == 0).fillna(0)


@variable
def revenus_agricoles(revenu_activite, sect):
    return revenu_activite.where(sect == SECT_AGRICOLE).fillna(0)


# --- Revenus hors emploi (fr2a ventilé selon fr1) ---


@variable
def montant_hors_emploi(fr2a, source_hors_emploi):
    """Montants aberrants (> 10 millions) remplacés par la moyenne."""
    montant = fr2a.where(~source_hors_emploi.isin([Source.NON_CONCERNE, Source.NON_DECLARE]))
    return montant.where(~((montant > REVENU_HORS_EMPLOI_PLAFOND) & montant.notna()), f32(montant.mean()))


def _selon_source(montant, source, *sources):
    return montant.where(source.isin(sources)).fillna(0)


@variable
def hors_emploi_commission(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.COMMISSION_HONORAIRES)


@variable
def hors_emploi_retraite(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.RETRAITE)


@variable
def pension_invalidite(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.PENSION_INVALIDITE)


@variable
def hors_emploi_location_immobiliere(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.LOCATION_IMMOBILIERE)


@variable
def hors_emploi_location_vehicule(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.LOCATION_VEHICULE)


@variable
def hors_emploi_autre(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.AUTRE_NON_MONETAIRE, Source.AUTRE_MONETAIRE)


@variable
def hors_emploi_actions(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.ACTIONS_OBLIGATIONS)


@variable
def hors_emploi_interets(montant_hors_emploi, source_hors_emploi):
    return _selon_source(montant_hors_emploi, source_hors_emploi, Source.INTERETS)


@variable
def autres_revenus(hors_emploi_commission, hors_emploi_location_vehicule, hors_emploi_autre, e14b, d5):
    """e14b : revenu de l'activité secondaire ; d5 : prestations d'assurance maladie."""
    return rowtotal(rowtotal(hors_emploi_commission, hors_emploi_location_vehicule, hors_emploi_autre), e14b, d5)


@variable
def autres_revenus_capital(hors_emploi_actions, hors_emploi_interets):
    return rowtotal(hors_emploi_actions, hors_emploi_interets)


# --- Transferts reçus (ftr2) selon l'expéditeur (ftr7) et sa résidence (ftr8) ---


@variable
def expediteur_a_l_etranger(ftr8):
    return (ftr8 > ResidenceExpediteur.RURAL) & ftr8.notna()


@variable
def expediteur_au_senegal(ftr8):
    return le(ftr8, ResidenceExpediteur.RURAL)


def _selon(montant, condition):
    return montant.where(condition).fillna(0)


# Reprise du do-file : pour un expéditeur non renseigné (une personne), le montant est réaffecté sans recodage des
# manquants (un ftr2 manquant reste manquant, sans effet sur les sommes).


@variable
def transferts_personnes_etranger(transfert_recu, ftr7, expediteur_a_l_etranger):
    personne = ftr7.isin(EXPEDITEURS_PERSONNES)
    return _selon(transfert_recu, expediteur_a_l_etranger & personne).where(
        ~(expediteur_a_l_etranger & ftr7.isna()), transfert_recu
    )


@variable
def transferts_personnes_senegal(transfert_recu, ftr7, expediteur_au_senegal):
    personne = ftr7.isin(EXPEDITEURS_PERSONNES)
    return _selon(transfert_recu, expediteur_au_senegal & personne).where(
        ~(expediteur_au_senegal & ftr7.isna()), transfert_recu
    )


@variable
def transferts_organisations_etranger(transfert_recu, ftr7, expediteur_a_l_etranger):
    return _selon(transfert_recu, expediteur_a_l_etranger & ftr7.isin(EXPEDITEURS_ORGANISATIONS))


@variable
def transferts_organisations_senegal(transfert_recu, ftr7, expediteur_au_senegal):
    return _selon(transfert_recu, expediteur_au_senegal & ftr7.isin(EXPEDITEURS_ORGANISATIONS))


@variable
def transferts_etat_etranger(transfert_recu, ftr7, expediteur_a_l_etranger):
    return _selon(transfert_recu, expediteur_a_l_etranger & (ftr7 == EXPEDITEUR_ETAT))


@variable
def autres_transferts(
    transferts_personnes_senegal,
    transferts_personnes_etranger,
    transferts_organisations_senegal,
    transferts_organisations_etranger,
    transferts_etat_etranger,
):
    return rowtotal(
        transferts_personnes_senegal,
        transferts_personnes_etranger,
        transferts_organisations_senegal,
        transferts_organisations_etranger,
        transferts_etat_etranger,
    )


# --- Covariables de l'individu ---


@variable
def cov_i_lien_cm(b1):
    sortie = vide(b1.index)
    for code in (LienParente.CHEF, LienParente.CONJOINT, LienParente.ENFANT, LienParente.PERE_MERE):
        sortie[b1 == code] = code
    sortie[entre(b1, LienParente.FRERE_SOEUR, LienParente.AUTRE_PARENT)] = 5
    sortie[b1 == LienParente.NON_APPARENTE] = 6
    sortie[b1 == LienParente.DOMESTIQUE] = 7
    return sortie


@variable
def cov_i_statut_matrimonial(b4):
    sortie = vide(b4.index)
    sortie[le(b4, SituationMatrimoniale.MARIE_4_EPOUSES_ET_PLUS) | (b4 == SituationMatrimoniale.CONCUBINAGE)] = MARIE
    sortie[b4 == SituationMatrimoniale.CELIBATAIRE] = CELIBATAIRE
    sortie[b4.isin([SituationMatrimoniale.VEUF, SituationMatrimoniale.DIVORCE])] = VEUF_DIVORCE
    sortie[b4.isna()] = NON_CONCERNE
    return sortie


@variable
def cov_i_classe_frequente(c9):
    sortie = vide(c9.index)
    sortie[c9 == Classe.MATERNELLE] = MATERNELLE
    sortie[entre(c9, Classe.CI, Classe.CM2)] = PRIMAIRE
    sortie[entre(c9, Classe.SIXIEME, Classe.TERMINALE)] = SECONDAIRE
    sortie[entre(c9, Classe.SUPERIEUR_1RE_ANNEE, Classe.SUPERIEUR_6E_ANNEE_ET_PLUS)] = SUPERIEUR
    return sortie


@variable
def cov_i_type_ecole(c10):
    return recoder(
        c10,
        [
            (ECOLE_PUBLIQUE, c10 == Etablissement.PUBLIC),
            (ECOLE_PRIVEE, (c10 >= Etablissement.FRANCO_ARABE) & (c10 <= Etablissement.NON_DECLARE)),
        ],
    )


@variable
def cov_i_cadre(e12):
    return recoder(
        e12,
        [
            (CADRE, e12.isin([Csp.CADRE_SUPERIEUR, Csp.CADRE_MOYEN])),
            (NON_CADRE, (e12 >= Csp.EMPLOYE_QUALIFIE) & (e12 <= 99)),
        ],
    )


# --- Grandeurs du ménage (fichier ménage, consommation), recopiées ou réparties entre ses membres ---


@variable
def cov_m_taille(a07b, a08):
    return pd.DataFrame({"a07b": a07b, "a08": a08}).groupby(["a07b", "a08"]).a07b.transform("size").astype(float)


@variable
def cov_m_urbain_rural(a07b, a08, menage_a07b, menage_a08, menage_milieu):
    return au_menage(a07b, a08, menage_a07b, menage_a08, menage_milieu)


@variable
def transferts_sociaux(a07b, a08, menage_a07b, menage_a08, menage_P2):  # noqa: N803 (nom du groupe de l'enquête)
    """P2_1..P2_8 : montants reçus des programmes sociaux (nutrition, emploi des jeunes, bourses…)."""
    return au_menage(a07b, a08, menage_a07b, menage_a08, rowtotal(*[menage_P2[c] for c in menage_P2.columns]))


@variable
def autoconsommation(a07b, a08, menage_a07b, menage_a08, menage_I8):  # noqa: N803 (nom du groupe de l'enquête)
    """I8_1..I8_3 : valeur des produits agricoles, d'élevage et de pêche autoconsommés."""
    return au_menage(a07b, a08, menage_a07b, menage_a08, rowtotal(*[menage_I8[c] for c in menage_I8.columns]))


@variable
def loyer_impute(hh_id, consommation):
    loyer = consommation.loc[consommation.prod_id == PRODUIT_LOYER_IMPUTE].set_index("hh_id").depense
    return hh_id.map(loyer)


@variable
def consommation_par_durabilite(consommation):
    """Table du ménage (index hh_id) : colonnes 0.0 (non durables) et 1.0 (durables)."""
    return consommation.groupby(["hh_id", "durable"]).depense.sum().unstack("durable")


@variable
def consommation_non_durable(hh_id, consommation_par_durabilite):
    return hh_id.map(consommation_par_durabilite.get(0.0))


@variable
def cov_m_conso_inclu_equipement(hh_id, consommation_par_durabilite):
    par_durabilite = consommation_par_durabilite
    return hh_id.map(rowtotal(par_durabilite.get(0.0), par_durabilite.get(1.0)))


@variable
def autoconsommation_par_personne(autoconsommation, cov_m_taille):
    return f32(autoconsommation / cov_m_taille)


@variable
def loyer_impute_par_personne(loyer_impute, cov_m_taille):
    return f32(loyer_impute / cov_m_taille)


@variable
def transferts_publics(c12, pension_invalidite, transferts_sociaux, cov_m_taille):
    """c12 : bourse ; transferts des programmes sociaux répartis entre les membres."""
    return rowtotal(c12, pension_invalidite, f32(transferts_sociaux / cov_m_taille))


# --- Colonnes produites : montants après correction des valeurs aberrantes, dans l'ordre du fichier produit ---


@variable
def rev_i_salaires_formels(salaires_formels, ordre_lignes):
    return corriger(salaires_formels, ordre_lignes)


@variable
def rev_i_salaires_informels(salaires_informels, ordre_lignes):
    return corriger(salaires_informels, ordre_lignes)


@variable
def rev_i_independants_taxe(independants_taxes, ordre_lignes):
    return corriger(independants_taxes, ordre_lignes)


@variable
def rev_i_independants_Ntaxe(independants_non_taxes, ordre_lignes):  # noqa: N802 (nom de la colonne du fichier livré)
    return corriger(independants_non_taxes, ordre_lignes)


@variable
def rev_i_agricoles(revenus_agricoles, ordre_lignes):
    return corriger(revenus_agricoles, ordre_lignes)


@variable
def rev_i_locatifs(hors_emploi_location_immobiliere, ordre_lignes):
    return corriger(hors_emploi_location_immobiliere, ordre_lignes)


@variable
def rev_i_pensions(hors_emploi_retraite, ordre_lignes):
    return corriger(hors_emploi_retraite, ordre_lignes)


@variable
def rev_i_autres_revenus_capital(autres_revenus_capital, ordre_lignes):
    return corriger(autres_revenus_capital, ordre_lignes)


@variable
def rev_i_autres(autres_revenus, ordre_lignes):
    return corriger(autres_revenus, ordre_lignes)


@variable
def rev_i_autres_transferts(autres_transferts, ordre_lignes):
    return corriger(autres_transferts, ordre_lignes)


@variable
def rev_i_autoconsommation(autoconsommation_par_personne, ordre_lignes):
    return corriger(autoconsommation_par_personne, ordre_lignes)


@variable
def rev_i_loyers_imputes(loyer_impute_par_personne, ordre_lignes):
    return corriger(loyer_impute_par_personne, ordre_lignes)


@variable
def rev_i_transferts_publics(transferts_publics, ordre_lignes):
    return corriger(transferts_publics, ordre_lignes)


@variable
def cov_m_conso(consommation_non_durable, ordre_lignes):
    return corriger(consommation_non_durable, ordre_lignes, simple_precision=False)


# --- Assemblage ---

COLONNES = [
    "hh_id",
    "pers_id",
    "pond_i",
    "cov_m_region",
    "cov_i_age",
    "cov_i_no_pere",
    "cov_i_no_mere",
    "cov_i_secteur_publique_prive",
    "cov_i_secteur_formel_informel",
    "cov_i_secteur_calage",
    "cov_i_secteur_activite",
    "cov_i_categorie_CGU",
    "rev_i_salaires_formels",
    "rev_i_salaires_informels",
    "rev_i_independants_taxe",
    "rev_i_independants_Ntaxe",
    "rev_i_agricoles",
    "rev_i_locatifs",
    "rev_i_pensions",
    "rev_i_autres_revenus_capital",
    "rev_i_autres",
    "rev_i_autres_transferts",
    "cov_i_lien_cm",
    "cov_i_statut_matrimonial",
    "cov_i_classe_frequente",
    "cov_i_type_ecole",
    "cov_i_cadre",
    "cov_i_sexe",
    "cov_m_taille",
    "cov_m_urbain_rural",
    "cov_m_conso",
    "cov_m_conso_inclu_equipement",
    "rev_i_autoconsommation",
    "rev_i_loyers_imputes",
    "rev_i_transferts_publics",
    "cov_i_taxe_Ntaxe",
]

GRAPHE = Graphe(sys.modules[__name__])
GROUPES_MENAGE = ("P2", "I8")  # groupes de colonnes du fichier ménage lus en bloc (entrées menage_P2, menage_I8)


def entrees(enquete, consommation):
    """Entrées du graphe : variables du fichier individus ; variables du fichier ménage préfixées ``menage_``
    (``menage_P2``, ``menage_I8`` : tables des colonnes P2_*, I8_*, dans l'ordre du fichier) ; ``consommation``."""
    individus = pd.read_stata(enquete / FICHIER_INDIVIDUS, convert_categoricals=False)
    donnees = dict(individus.items())
    menages = pd.read_stata(enquete / FICHIER_MENAGES, convert_categoricals=False)
    donnees.update({f"menage_{c}": menages[c] for c in ("a07b", "a08", "milieu")})
    for groupe in GROUPES_MENAGE:
        donnees[f"menage_{groupe}"] = menages[[c for c in menages.columns if c.startswith(f"{groupe}_")]]
    donnees["consommation"] = consommation
    return donnees


def calculer(enquete, consommation, cibles=COLONNES, cache=None):
    """Toutes les variables nécessaires aux ``cibles`` (``{nom: valeur}``, intermédiaires comprises)."""
    return GRAPHE.calculer(list(cibles) + ["ordre_lignes"], entrees(enquete, consommation), cache)


def construire_revenus(enquete, consommation):
    """Table individuelle équivalente à TaxeIneq_inc_harm_SEN.dta (codes numériques ; étiquettes : ETIQUETTES)."""
    valeurs = calculer(enquete, consommation)
    lignes = valeurs["ordre_lignes"]
    table = pd.DataFrame({c: valeurs[c].reindex(lignes) for c in COLONNES})
    return table.reset_index(drop=True)
