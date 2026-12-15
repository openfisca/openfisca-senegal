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
    assert LIGNAGE.verifier_references(os.environ["OPENFISCA_SENEGAL_TAXINEQ_DO"]) == []


def test_copie_conforme_du_socle():
    lignage = pytest.importorskip("socle.lignage")
    assert lignage.verifier_copie(DOSSIER_DATA / "_lignage.py")


def test_cibles_conformes_a_la_correspondance_du_modele():
    correspondance = pytest.importorskip("openfisca_ceq_afrique_ouest.data_ceq_correspondence")
    attendu = {
        **correspondance.model_by_data_id_variable,
        **correspondance.model_by_data_role_index_variable,
        **correspondance.ceq_input_by_harmonized_variable,
        **correspondance.ceq_intermediate_by_harmonized_variable,
        **correspondance.non_ceq_input_by_harmonized_variable,
        **correspondance.other_model_by_harmonized_person_variable,
    }
    attendu.update({colonne: variable for variable, colonne in correspondance.data_by_model_weight_variable.items()})
    attendu = {c: v for c, v in attendu.items() if c in LIGNAGE.fichier("TaxeIneq_inc_harm_SEN.dta")}
    assert LIGNAGE.verifier_cibles("openfisca-ceq-afrique-ouest", attendu) == []


def test_graphe_des_revenus():
    """Chaque colonne produite est une variable du graphe, et toute variable calculée sert une colonne produite."""
    from openfisca_senegal.data.revenus import COLONNES, GRAPHE

    assert set(COLONNES) <= set(GRAPHE.noeuds)
    assert set(GRAPHE.noeuds) - GRAPHE.amont(COLONNES + ["ordre_lignes"]) == set()
    assert set(LIGNAGE.fichier("TaxeIneq_inc_harm_SEN.dta")) == set(COLONNES)


def test_graphe_de_la_consommation():
    """Toute table calculée sert la consommation, qui est l'entrée du même nom du graphe des revenus ; chaque colonne
    du fichier de consommation a pour étape ce nœud."""
    from openfisca_senegal.data import revenus
    from openfisca_senegal.data.consommation import GRAPHE

    assert set(GRAPHE.noeuds) - GRAPHE.amont(["consommation"]) == set()
    assert "consommation" in revenus.GRAPHE.entrees()
    assert set(GRAPHE.entrees()) == {"menages", "equipements", "a07b", "a08", "ftv2"}
    assert {c.etape for c in LIGNAGE.colonnes if c.fichier == "TaxeIneq_prdt_SEN.dta"} == {
        "openfisca_senegal.data.consommation:consommation"
    }
