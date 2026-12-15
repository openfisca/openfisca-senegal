"""Dépenses de consommation par ménage et par produit, ESPS 2011.

Réplique de ``03-prepare-data-sen/3a-gen-cons-data.do`` (projet TaxIneq, AFD, 2020), qui produit
``TaxeIneq_prdt_SEN.dta``. Entrées : les fichiers bruts de l'ESPS 2011 (ANSD) et la table des produits
``parametres/produits_esps_2011.csv`` (libellé du classeur TaxIneq ``Produits_SEN.xlsx``, feuille ``Prdts+taxe_SEN`` ;
poste de dépense recopié du do-file).

Chaque table intermédiaire est une fonction marquée ``@variable`` dont les paramètres nomment les tables (ou variables
brutes) qu'elle lit ; le graphe (``GRAPHE``) en est dérivé. Entrées : les tables ``menages`` et ``equipements`` et les
variables ``a07b``, ``a08``, ``ftv2`` du fichier individus. Le nœud final ``consommation`` est l'entrée du même nom du
graphe des revenus.

Écart au do-file disponible (daté du 08/07/2020), constaté sur le fichier livré (21/12/2021) et reproduit : les lignes
de dépense nulle sont retirées (les manquantes restent) et le libellé du classeur est repris pour toutes les lignes.
"""

import sys
from importlib import resources

import numpy as np
import pandas as pd

from openfisca_senegal.data._lignage import Graphe, variable
from openfisca_senegal.data._stata import chaine, corriger_aberrants
from openfisca_senegal.data.esps_2011 import (
    FICHIER_EQUIPEMENTS,
    FICHIER_INDIVIDUS,
    FICHIER_MENAGES,
    StatutOccupation,
)

# Produits de la section dépenses (depprod_*) retirés par le do-file.
PRODUITS_EXCLUS = [
    (7, 14),  # dépenses de consommation de l'année 2010/2011
    (16, 24),  # dépenses de santé individuelles
    (42, 44),  # autoconsommation
    (301, None),  # valeurs d'usage
]
EQUIPEMENT = 1000  # prod_id d'un équipement = 1000 + code g0
ACQUISITION_RECENTE = 1  # g4 <= 1 : équipement acquis depuis un an au plus

# Postes dont les valeurs aberrantes sont corrigées, avec les produits concernés (ordre du do-file).
CORRECTIONS = {
    "Education": [1, 2, 3, 4, 5],
    "Logement et charges": [117, 107, 127, 97],
    "Autres": [1054, 105, 106, 113, 123],
    "Fetes/ceremonies": [121, 122],
    "Alimentation": list(range(46, 96)) + [118, 201, 202, 203],
}
SEUIL_ABERRANTS = 3
PRODUIT_LOYER_IMPUTE = 143
PRODUIT_TRANSFERTS_VERSES = 1057


def identifiant_menage(a07b, a08):
    return chaine(a07b) + "0" + chaine(a08)


@variable
def produits():
    """Table des produits (prod_id, label, poste)."""
    with resources.files("openfisca_senegal.data.parametres").joinpath("produits_esps_2011.csv").open() as f:
        produits = pd.read_csv(f)
    produits["poste"] = produits.poste.fillna("")
    return produits


@variable
def depenses_section(menages):
    """Dépenses par produit de la section des dépenses du ménage (depprod_*), en long, produits exclus retirés."""
    colonnes = [c for c in menages.columns if c.startswith("depprod_")]
    longue = menages[["a07b", "a08"] + colonnes].melt(id_vars=["a07b", "a08"], var_name="prod_id", value_name="depense")
    longue["prod_id"] = longue.prod_id.str.removeprefix("depprod_").astype(int)
    exclus = pd.Series(False, index=longue.index)
    for debut, fin in PRODUITS_EXCLUS:
        exclus |= (longue.prod_id >= debut) & ((longue.prod_id <= fin) if fin is not None else True)
    return longue[~exclus]


@variable
def achats_equipements(equipements):
    """Achats d'équipements lourds dans l'année (prod_id = 1000 + code g0)."""
    equipements = equipements[equipements.estlourd == 1]
    # g2 : nombre possédé ; g3 : nombre il y a un an ; g4 : ancienneté (années) ; g5 : valeur à l'acquisition.
    # Le do-file compte une acquisition quand g3 - g2 > 0, soit moins d'équipements qu'il y a un an d'après les
    # libellés de l'enquête : question ouverte (inversion de g2 et g3 ?). Reproduit tel quel.
    variation = equipements.g3 - equipements.g2
    acquis = (variation > 0) & variation.notna()
    recent = equipements.g4 <= ACQUISITION_RECENTE  # faux si g4 manque, comme en Stata
    return pd.DataFrame(
        {
            "a07b": equipements.a07b,
            "a08": equipements.a08,
            "prod_id": equipements.g0.astype(float) + EQUIPEMENT,
            "depense": np.where(recent & acquis, variation * equipements.g5, np.nan),
        }
    )


@variable
def depenses_brutes(achats_equipements, depenses_section, produits):
    """Achats d'équipements puis dépenses de la section, avec le poste de chaque produit (hh_id, prod_id, depense,
    poste)."""
    brut = pd.concat([achats_equipements, depenses_section], ignore_index=True)
    brut["hh_id"] = identifiant_menage(brut.a07b, brut.a08)
    # merge m:1 sans « keep » : les produits de la table absents des données donnent une ligne sans ménage.
    brut = brut.merge(produits[["prod_id", "poste"]], on="prod_id", how="outer")
    brut["hh_id"] = brut.hh_id.fillna("")
    brut["poste"] = brut.poste.fillna("")
    return brut[["hh_id", "prod_id", "depense", "poste"]]


@variable
def statut_occupation(menages):
    """Statut d'occupation du logement (h2) indexé par hh_id."""
    return pd.DataFrame({"h2": menages.h2.values}, index=identifiant_menage(menages.a07b, menages.a08).values)


def corriger_poste(depenses, poste, produits_corriges, statut_occupation=None):
    """Somme par ménage et produit, passage en large (cases vides créées), correction, retour en long."""
    large = depenses[depenses.poste == poste].groupby(["hh_id", "prod_id"]).depense.sum().unstack("prod_id")
    if statut_occupation is not None:
        large = large.join(statut_occupation, how="inner")
        large.index.name = "hh_id"
        # Loyer imputé nul pour les ménages non propriétaires.
        non_proprietaire = (large.h2 >= StatutOccupation.LOCATAIRE) & large.h2.notna()
        large.loc[non_proprietaire, PRODUIT_LOYER_IMPUTE] = 0
        large = large.drop(columns="h2")
        large.columns.name = "prod_id"
    for produit in produits_corriges:
        large[produit] = corriger_aberrants(large[produit], SEUIL_ABERRANTS)
    longue = large.stack(future_stack=True).rename("depense").reset_index()
    longue["poste"] = poste
    return longue


@variable
def poste_education(depenses_brutes):
    return corriger_poste(depenses_brutes, "Education", CORRECTIONS["Education"])


@variable
def poste_logement(depenses_brutes, statut_occupation):
    """Logement et charges : loyer imputé mis à zéro pour les non-propriétaires, puis correction."""
    return corriger_poste(depenses_brutes, "Logement et charges", CORRECTIONS["Logement et charges"], statut_occupation)


@variable
def poste_autres(depenses_brutes):
    return corriger_poste(depenses_brutes, "Autres", CORRECTIONS["Autres"])


@variable
def poste_fetes(depenses_brutes):
    return corriger_poste(depenses_brutes, "Fetes/ceremonies", CORRECTIONS["Fetes/ceremonies"])


@variable
def poste_alimentation(depenses_brutes):
    return corriger_poste(depenses_brutes, "Alimentation", CORRECTIONS["Alimentation"])


@variable
def depenses_corrigees(depenses_brutes, poste_education, poste_logement, poste_autres, poste_fetes, poste_alimentation):
    """Postes non corrigés (ordre d'origine), puis chaque poste corrigé dans l'ordre du do-file : même ordre de lignes
    que les remplacements successifs du do-file (chaque correction ne lit que les lignes de son poste)."""
    return pd.concat(
        [
            depenses_brutes[~depenses_brutes.poste.isin(CORRECTIONS)],
            poste_education,
            poste_logement,
            poste_autres,
            poste_fetes,
            poste_alimentation,
        ],
        ignore_index=True,
    )


@variable
def transferts_verses(a07b, a08, ftv2):
    """Transferts versés par les membres (ftv2), sommés par ménage : produit 1057."""
    individus = pd.DataFrame({"hh_id": identifiant_menage(a07b, a08), "ftv2": ftv2})
    transferts = individus.groupby("hh_id", sort=False).ftv2.sum().rename("depense").reset_index()
    transferts["prod_id"] = PRODUIT_TRANSFERTS_VERSES
    transferts["poste"] = ""
    return transferts


@variable
def consommation(depenses_corrigees, transferts_verses, produits):
    """Table ménage × produit (hh_id, prod_id, depense, label, durable), équivalente à TaxeIneq_prdt_SEN.dta."""
    depenses = pd.concat([depenses_corrigees, transferts_verses], ignore_index=True)
    depenses["durable"] = (depenses.poste == "Equipement").astype(float)
    depenses = depenses[depenses.depense != 0].copy()
    depenses["label"] = depenses.prod_id.map(produits.set_index("prod_id").label).fillna("")
    return depenses[["hh_id", "prod_id", "depense", "label", "durable"]].reset_index(drop=True)


GRAPHE = Graphe(sys.modules[__name__])


def entrees(enquete):
    """Entrées du graphe : tables ``menages`` et ``equipements``, variables a07b, a08, ftv2 du fichier individus."""
    individus = pd.read_stata(enquete / FICHIER_INDIVIDUS, columns=["a07b", "a08", "ftv2"], convert_categoricals=False)
    donnees = dict(individus.items())
    donnees["menages"] = pd.read_stata(enquete / FICHIER_MENAGES, convert_categoricals=False)
    donnees["equipements"] = pd.read_stata(enquete / FICHIER_EQUIPEMENTS, convert_categoricals=False)
    return donnees


def calculer(enquete, cibles=("consommation",), cache=None):
    """Toutes les tables nécessaires aux ``cibles`` (``{nom: valeur}``, intermédiaires comprises)."""
    return GRAPHE.calculer(list(cibles), entrees(enquete), cache)


def construire_consommation(enquete):
    """Table ménage × produit (hh_id, prod_id, depense, label, durable), équivalente à TaxeIneq_prdt_SEN.dta."""
    return calculer(enquete)["consommation"]
