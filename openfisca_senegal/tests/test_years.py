"""Toutes les variables à formule calculent pour chaque année d'enquête ou de cas type, dans chaque mode.

Gabarit du socle (public-policy-guides/core, docs/conventions/tests-modeles.md et gabarits/test_years.py), tiré de
ce test (ex-test_annees.py, 0.29.17). Un paramètre qui s'éteint (valeur nulle à partir d'une date) casse toute formule
qui n'est pas découpée par régime : c'est ainsi que l'inversion du salaire a échoué pour toute année à partir de 2013
jusqu'à 0.29.15 ; un cas type d'une seule année ne le voit pas.
"""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_senegal import CountryTaxBenefitSystem

# 1. Années d'enquête et de cas type : ESPS 2011 (données TaxIneQ du lab), EHCVM 2018-2019 et 2021-2022, cas types du
#    guide (2014, 2023) et année récente sûre du guide (2025).
YEARS = ["2011", "2014", "2018", "2019", "2021", "2022", "2023", "2025"]

# 2. Variables dont une entrée vient d'un autre paquet. Règle commune des modèles (roadmap, 26/12/2026 ; socle,
#    docs/conventions/modele-openfisca.md) : les revenus sont des entrées de l'injecteur d'enquête (ici posées par
#    INCOMES) ; les impôts indirects relèvent du cadre CEQ (openfisca-ceq-afrique-ouest calcule `tva` à partir de la
#    consommation et des taux effectifs), donc `impots_indirects` ne se calcule pas dans le modèle seul.
OUTSIDE_MODEL: set[str] = {"impots_indirects"}

# 3. Modes du système : inversion du net vers le brut, ou calcul direct depuis le brut.
MODES = {"inversion": {"inversion": True}, "direct": {"inversion": False}}

# 4. Revenus de la première personne (nets en inversion, bruts sinon) et variantes de personne (barème cadre).
INCOMES = {
    "inversion": {"salaire": 2e6, "pension_retraite": 1e6, "revenu_non_salarie": 3e6, "revenu_locatif": 1e6},
    "direct": {
        "salaire_brut": 2.5e6,
        "pension_retraite_brut": 1.2e6,
        "revenu_non_salarie_brut": 3e6,
        "revenu_foncier_brut": 1e6,
    },
}
PERSON_CASES = {"non_cadre": {"est_cadre": False}, "cadre": {"est_cadre": True}}


def _input_period(tbs, name: str, year: str) -> str:
    """Chaque entrée est posée à sa propre période (une entrée mensuelle sans set_input refuse une valeur annuelle)."""
    period = tbs.variables[name].definition_period
    return year if period in ("year", "eternity") else f"{year}-01"


def _situation(tbs, mode: str, year: str, case: dict) -> dict:
    """Ménage de deux personnes : la personne de référence (revenus) et son conjoint."""
    person = {name: {_input_period(tbs, name, year): value} for name, value in {**INCOMES[mode], **case}.items()}
    return {
        "persons": {"a": person, "b": {}},
        "households": {"m": {"personne_de_reference": ["a"], "conjoint": ["b"]}},
    }


@pytest.mark.parametrize("case", sorted(PERSON_CASES))
@pytest.mark.parametrize("year", YEARS)
@pytest.mark.parametrize("mode", sorted(MODES))
def test_every_formula_computes(mode, year, case):
    tbs = CountryTaxBenefitSystem(**MODES[mode])
    simulation = SimulationBuilder().build_from_entities(tbs, _situation(tbs, mode, year, PERSON_CASES[case]))
    errors = {}
    for name, variable in sorted(tbs.variables.items()):
        if not variable.formulas or name in OUTSIDE_MODEL:
            continue
        period = year if variable.definition_period in ("year", "eternity") else f"{year}-01"
        try:
            simulation.calculate(name, period)
        except Exception as error:  # noqa: BLE001 - tout échec est rapporté, aucun n'arrête le balayage
            errors[name] = f"{type(error).__name__}: {error}"[:200]
    assert not errors, errors
