"""Cohérence du lignage des colonnes produites (sans données d'enquête).

La vérification des lignes du do-file demande les scripts du projet TaxIneq (``OPENFISCA_SENEGAL_TAXINEQ_DO`` :
dossier ``do``) ; elle est sautée sinon. Les statuts sont vérifiés par le test de reproduction.
"""

import os
from pathlib import Path

import pytest

from openfisca_senegal.data.lignage_esps_2011 import LIGNAGE

DOSSIER_DATA = Path(__file__).resolve().parents[2] / "data"


def test_etapes_et_variables_brutes():
    assert LIGNAGE.verifier_etapes() == []


def test_documentation_a_jour():
    """``data/LIGNAGE.md`` = ``python -m openfisca_senegal.data lignage > openfisca_senegal/data/LIGNAGE.md``."""
    attendu = LIGNAGE.markdown("Lignage des fichiers TaxIneq de l'ESPS 2011")
    assert (DOSSIER_DATA / "LIGNAGE.md").read_text(encoding="utf-8") == attendu


@pytest.mark.skipif(not os.environ.get("OPENFISCA_SENEGAL_TAXINEQ_DO"), reason="do-files TaxIneq absents")
def test_lignes_des_do_files():
    assert LIGNAGE.verifier_sources(os.environ["OPENFISCA_SENEGAL_TAXINEQ_DO"]) == []


def test_copie_conforme_du_socle():
    lignage = pytest.importorskip("socle.lignage")
    assert lignage.verifier_copie(DOSSIER_DATA / "_lignage.py")
