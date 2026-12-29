"""Droits d'accises avant le CGI 2012 : loi n° 2009-19 du 9 mars 2009 (J.O. n° 6480 du 18 juillet 2009)."""

import pytest

from openfisca_senegal import CountryTaxBenefitSystem


@pytest.fixture(scope="module")
def droits_accises():
    tbs = CountryTaxBenefitSystem(inversion=False)
    return tbs.parameters.prelevements_obligatoires.impots_indirects.droits_accises


@pytest.mark.parametrize(
    "nom, valeur",
    [("tabacs", 0.45), ("alcools", 0.4), ("autres_boissons", 0.0275)],
)
def test_taux_loi_2009_19(droits_accises, nom, valeur):
    assert droits_accises.children[nom]("2011-01-01") == pytest.approx(valeur)
    assert droits_accises.children[nom]("2012-12-31") == pytest.approx(valeur)


def test_pas_de_taux_avant_loi_2009_19(droits_accises):
    assert droits_accises.children["tabacs"]("2009-07-21") is None
