"""Toutes les variables à formule calculent pour chaque année d'enquête ou de cas type, dans les deux modes.

Un paramètre qui s'éteint (valeur nulle à partir d'une date) casse toute formule qui n'est pas découpée par régime :
c'est ainsi que l'inversion du salaire a échoué pour toute année à partir de 2013 jusqu'à 0.29.15.
"""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_senegal import CountryTaxBenefitSystem

ANNEES = ["2011", "2014", "2018", "2021", "2023", "2025"]
# Variables qui dépendent d'une autre fournie par openfisca-ceq-afrique-ouest (tva), absente du modèle seul.
HORS_MODELE = {"impots_indirects"}
REVENUS = {
    True: {"salaire": 2e6, "pension_retraite": 1e6, "revenu_non_salarie": 3e6, "revenu_locatif": 1e6},
    False: {
        "salaire_brut": 2.5e6,
        "pension_retraite_brut": 1.2e6,
        "revenu_non_salarie_brut": 3e6,
        "revenu_foncier_brut": 1e6,
    },
}


@pytest.mark.parametrize("inversion", [True, False])
@pytest.mark.parametrize("annee", ANNEES)
@pytest.mark.parametrize("est_cadre", [False, True])
def test_toutes_les_variables_calculent(inversion, annee, est_cadre):
    tbs = CountryTaxBenefitSystem(inversion=inversion)
    individu = {nom: {annee: valeur} for nom, valeur in REVENUS[inversion].items()}
    individu["est_cadre"] = {annee: est_cadre}
    simulation = SimulationBuilder().build_from_entities(
        tbs,
        {
            "persons": {"a": individu, "b": {}},
            "households": {"m": {"personne_de_reference": ["a"], "conjoint": ["b"]}},
        },
    )
    erreurs = {}
    for nom, variable in sorted(tbs.variables.items()):
        if not variable.formulas or nom in HORS_MODELE:
            continue
        periode = annee if variable.definition_period in ("year", "eternity") else f"{annee}-01"
        try:
            simulation.calculate(nom, periode)
        except Exception as erreur:  # noqa: BLE001
            erreurs[nom] = f"{type(erreur).__name__}: {erreur}"[:200]
    assert not erreurs, erreurs
