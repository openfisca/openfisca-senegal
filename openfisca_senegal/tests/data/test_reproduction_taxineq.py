"""Reproduction des fichiers TaxIneq (Stata) à partir des fichiers bruts de l'ESPS 2011.

Ces tests demandent les données sous licence de l'ANSD et les fichiers Stata livrés ; ils sont sautés sinon :

- ``OPENFISCA_SENEGAL_ESPS_2011`` : dossier DONNEES de l'ESPS 2011 ;
- ``OPENFISCA_SENEGAL_TAXINEQ`` : dossier contenant TaxeIneq_prdt_SEN.dta et TaxeIneq_inc_harm_SEN.dta (oracle,
  lu seulement ici).

Résultat au 15/12/2026 : consommation, 281 395 lignes appariées, 280 986 montants égaux ou manquants des deux côtés et
409 au bruit de la simple précision (<= 0,0625 FCFA) ; revenus, 55 016 individus, 33 colonnes sur 35 strictement
égales, la consommation du ménage au bruit d'arrondi (<= 1 FCFA, relatif <= 1,2e-7).
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ENQUETE = os.environ.get("OPENFISCA_SENEGAL_ESPS_2011")
ORACLE = os.environ.get("OPENFISCA_SENEGAL_TAXINEQ")

pytestmark = pytest.mark.skipif(
    not (ENQUETE and ORACLE and Path(ENQUETE).is_dir() and Path(ORACLE).is_dir()),
    reason="données de l'ESPS 2011 ou fichiers TaxIneq absents",
)

TOLERANCE_RELATIVE = 2e-7  # simple précision de Stata


@pytest.fixture(scope="module")
def produits():
    from openfisca_senegal.data.production import construire

    return construire(Path(ENQUETE))


def egaux(attendu, obtenu):
    attendu, obtenu = attendu.astype(float), obtenu.astype(float)
    deux_manquants = attendu.isna() & obtenu.isna()
    proches = np.isclose(attendu, obtenu, rtol=TOLERANCE_RELATIVE, atol=0)
    return deux_manquants | proches


def test_effectifs(produits):
    consommation, revenus = produits
    assert len(consommation) == 281_395
    assert len(revenus) == 55_016
    assert revenus.hh_id.nunique() == 5_953
    assert not revenus.pers_id.duplicated().any()
    assert not consommation.duplicated(["hh_id", "prod_id"]).any()


def test_consommation(produits):
    consommation, _ = produits
    oracle = pd.read_stata(Path(ORACLE) / "TaxeIneq_prdt_SEN.dta")
    apparie = oracle.merge(consommation, on=["hh_id", "prod_id"], how="outer", indicator=True, suffixes=("_o", ""))
    assert (apparie._merge == "both").all()
    assert egaux(apparie.depense_o, apparie.depense).all()
    assert (apparie.label_o == apparie.label).all()
    assert (apparie.durable_o == apparie.durable).all()


def test_revenus(produits):
    _, revenus = produits
    oracle = pd.read_stata(Path(ORACLE) / "TaxeIneq_inc_harm_SEN.dta", convert_categoricals=False)
    apparie = oracle.merge(revenus, on="pers_id", how="outer", indicator=True, suffixes=("_o", ""))
    assert (apparie._merge == "both").all()
    assert set(oracle.columns) == set(revenus.columns)
    for colonne in sorted(set(oracle.columns) - {"pers_id"}):
        if oracle[colonne].dtype == object:
            assert (apparie[colonne + "_o"] == apparie[colonne]).all(), colonne
        else:
            assert egaux(apparie[colonne + "_o"], apparie[colonne]).all(), colonne
