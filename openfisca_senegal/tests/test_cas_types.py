"""Cas types canoniques (openfisca_senegal.cas_types) : définitions, SMIG, valeurs de 2011."""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_senegal import CountryTaxBenefitSystem
from openfisca_senegal.cas_types import definitions, situation, smig_mensuel

ANNEE = 2011


@pytest.fixture(scope="module")
def tbs():
    return CountryTaxBenefitSystem()


def calculer(tbs, nom, annee=ANNEE, **modifications):
    simulation = SimulationBuilder().build_from_entities(tbs, situation(nom, annee, tbs, **modifications))
    return lambda variable: simulation.calculate(variable, str(annee))


def test_definitions():
    cas = definitions()
    assert list(cas)[0] == "celibataire_smig"
    assert all(c["libelle"] for c in cas.values())


@pytest.mark.parametrize(
    ("annee", "attendu"),
    [(2011, 209.10 * 173.33), (2019, 317.313 * 173.33), (2020, 333.808 * 173.33)],
)
def test_smig(tbs, annee, attendu):
    assert smig_mensuel(tbs, annee) == pytest.approx(attendu)


def test_champs_inconnus():
    with pytest.raises(ValueError, match="inconnus"):
        situation("celibataire_smig", ANNEE, None, enfants=2)
    with pytest.raises(ValueError, match="statut"):
        situation("celibataire_smig", ANNEE, None, statut="marie")


def test_celibataire_smig(tbs):
    calcul = calculer(tbs, "celibataire_smig")
    brut = 12 * 209.10 * 173.33
    assert calcul("salaire_brut")[0] == pytest.approx(brut)
    # IPRES régime général 5,6 % et maladie 2 % (salarié), sous les plafonds au SMIG
    assert calcul("retraite_salarie")[0] == pytest.approx(0.056 * brut, abs=1)
    assert calcul("sante_salarie")[0] == pytest.approx(0.02 * brut, abs=1)
    assert calcul("nombre_de_parts")[0] == 1
    assert calcul("impot_revenu")[0] == 0


def test_couple_2_enfants(tbs):
    calcul = calculer(tbs, "couple_2_enfants")
    # marié, conjoint sans revenu (1 part), 2 enfants (2 × 0,5)
    assert calcul("nombre_de_parts")[0] == 3
    # maladie plafonnée (60 000 F par mois en 2011, rail légal)
    assert calcul("sante_salarie")[0] == pytest.approx(12 * 0.02 * 60_000)
    # à la main : brut 36 × 36 243,30 = 1 304 759 ; imposable = brut − retraite 5,6 % (73 066) − maladie
    # (14 400) = 1 217 293 ; droit proportionnel 11 % × (1 217 293 × (1 − 13,2 %) − 700 000) = 39 227 ;
    # droit progressif : 1 217 293 × 0,868 × 0,85 / 3 parts = 299 373 < 600 000, nul
    assert calcul("impot_revenu")[0] == pytest.approx(39_227, abs=1)


def test_amendement(tbs):
    calcul = calculer(tbs, "couple_2_enfants", salaires_smig=[3, 1])
    # conjoint salarié : demi-part du conjoint seulement
    assert calcul("nombre_de_parts")[0] == 2.5
    assert calcul("salaire_brut")[1] == pytest.approx(12 * 209.10 * 173.33)


def test_cadre(tbs):
    sans = calculer(tbs, "bi_actifs_cadre", cadre=False)("retraite_salarie")[0]
    avec = calculer(tbs, "bi_actifs_cadre")("retraite_salarie")[0]
    assert avec > sans


def test_retraite(tbs):
    calcul = calculer(tbs, "retraite")
    assert calcul("pension_retraite_brut")[0] == pytest.approx(2 * 12 * 209.10 * 173.33)
    assert calcul("salaire_brut")[0] == 0


def test_impot_2020(tbs):
    # Revenus de 2013 et après : impôt calculé sur salaire_imposable (brut moins cotisations salariales).
    calcul = calculer(tbs, "bi_actifs_cadre", 2020)
    imposable = calcul("salaire_imposable")[0]
    assert imposable == pytest.approx(3_772_576, abs=1)
    # à la main : abattement de 30 % plafonné à 900 000 F → 2 872 576, arrondi au millier inférieur 2 872 000 ;
    # barème 2013 : 20 % × (1 500 000 − 630 000) + 30 % × (2 872 000 − 1 500 000) = 174 000 + 411 600 = 585 600 ;
    # 2 parts (marié, conjoint salarié, 1 enfant) : réduction de 200 000 → 385 600
    assert calcul("impot_avant_reduction_famille")[0] == pytest.approx(585_600)
    assert calcul("impot_revenu")[0] == pytest.approx(385_600)


def test_retraite_2020(tbs):
    calcul = calculer(tbs, "retraite", 2020)
    # pension brute saisie gardée après 2013 (pas de fin de validité sur la variable)
    assert calcul("pension_retraite_brut")[0] == pytest.approx(2 * 12 * 333.808 * 173.33)
    # abattement d'au moins 1 800 000 F (CGI 2012, art. 164.1) : pension de 1 388 614 F non imposable
    assert calcul("impot_revenu")[0] == 0
