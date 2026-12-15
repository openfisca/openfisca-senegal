"""Équivalents des gestes Stata (sans données d'enquête)."""

import numpy as np
import pandas as pd

from openfisca_senegal.data._stata import chaine, corriger_aberrants, f32, le, lt, rowtotal


def test_manquant_plus_grand_que_tout():
    x = pd.Series([1.0, np.nan, 5.0])
    assert le(x, 3).tolist() == [True, False, False]
    assert lt(x, 3).tolist() == [True, False, False]


def test_rowtotal_ignore_les_manquants():
    a = pd.Series([1.0, np.nan, np.nan])
    b = pd.Series([2.0, 3.0, np.nan])
    assert rowtotal(a, b).tolist() == [3.0, 3.0, 0.0]


def test_f32_arrondit_en_simple_precision():
    assert f32(0.1) == float(np.float32(0.1))
    assert f32(16777217.0) == 16777216.0


def test_chaine():
    assert chaine(pd.Series([12.0, 3.0])).tolist() == ["12", "3"]


def test_corriger_aberrants_remplace_par_la_mediane_des_autres():
    valeurs = pd.Series([100.0] * 20 + [110.0] * 20 + [1e9, 0.0, np.nan])
    corrige = corriger_aberrants(valeurs, 3)
    assert corrige.iloc[40] == 105.0  # médiane des valeurs gardées
    assert corrige.iloc[41] == 0 and corrige.iloc[42] == 0  # zéro et manquant sortent à 0
    assert (corrige.iloc[:40] == valeurs.iloc[:40]).all()


def test_corriger_aberrants_une_seule_valeur():
    assert corriger_aberrants(pd.Series([0.0, 5.0]), 3).tolist() == [0.0, 5.0]
