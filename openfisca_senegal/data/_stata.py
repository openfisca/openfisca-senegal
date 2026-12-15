"""Équivalents pandas des gestes Stata utilisés par les do-files TaxIneq (AFD, 2020).

Trois conventions de Stata sont reproduites, faute de quoi les résultats s'écartent de l'oracle :

- une valeur manquante est plus grande que tout nombre : ``x <= k`` est faux et ``x >= k`` vrai quand ``x`` manque
  (le do-file ajoute alors ``& x != .``) ; voir :func:`le` et :func:`lt` ;
- ``gen`` crée par défaut une variable ``float`` : chaque résultat est arrondi en simple précision (:func:`f32`) ;
- ``egen rowtotal`` ignore les manquants (somme nulle si tout manque) et accumule terme à terme dans la nouvelle
  variable, arrondie à chaque pas quand elle est ``float`` : :func:`rowtotal`.
"""

import numpy as np
import pandas as pd


def f32(x):
    """Arrondi en simple précision (stockage d'un ``gen`` Stata), rendu en float64."""
    if np.isscalar(x):
        return float(np.float32(x))
    return pd.Series(x).astype("float32").astype("float64")


def le(x, k):
    """``x <= k`` au sens de Stata (faux si ``x`` manque)."""
    return x.notna() & (x <= k)


def lt(x, k):
    """``x < k`` au sens de Stata (faux si ``x`` manque)."""
    return x.notna() & (x < k)


def rowtotal(*colonnes):
    """``egen ... = rowtotal(...)`` : somme ligne à ligne en ignorant les manquants.

    Comme ``egen``, l'accumulation se fait dans la variable créée, de gauche à droite, avec un arrondi en simple
    précision à chaque terme (et non une seule fois sur la somme exacte).
    """
    total = pd.Series(0.0, index=pd.Series(colonnes[0]).index)
    for colonne in colonnes:
        total = f32(total + pd.Series(colonne, index=total.index).fillna(0))
    return total


def chaine(x):
    """``string(x)`` de Stata sur un identifiant entier."""
    return x.astype("int64").astype(str)


def corriger_aberrants(serie, seuil):
    """Bloc de correction des valeurs aberrantes des do-files TaxIneq.

    Sur le logarithme des valeurs non nulles, chaque valeur reçoit le nombre k (1 à 10) d'écarts-types qui la
    séparent de la moyenne ; celles à ``seuil`` écarts-types ou plus prennent la médiane des autres (``summarize,
    detail``). Les zéros et les manquants sortent à 0. Le logarithme est stocké en float, comme dans le do-file.
    """
    v = serie.where(serie != 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ln_v = f32(np.log(v))
    moyenne, ecart_type = ln_v.mean(), ln_v.std(ddof=1)
    sortie = v.copy()
    if ln_v.notna().any():
        niveau = pd.Series(0, index=v.index)
        if not np.isnan(ecart_type):
            for k in range(1, 11):
                hors = ln_v.notna() & ((ln_v >= moyenne + k * ecart_type) | (ln_v <= moyenne - k * ecart_type))
                niveau[hors] = k
        base = v[(niveau < seuil) & v.notna()]
        if len(base) > 0:
            sortie[niveau >= seuil] = base.median()
    return sortie.fillna(0)
