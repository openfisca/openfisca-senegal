"""Contribution globale unique (CGU), revenus de 2013 et après : calcul direct et inversion.

CGI 2012, art. 141 : barème marginal par catégorie (taux unique à partir de 2020, toutes les tranches au même taux)
et minimum de perception (art. 141-II). La CGU porte sur le revenu non salarial brut ; elle est nulle pour un
revenu nul ou négatif et pour les non-assujettis (``categorie_cgu == -1``).
"""

import numpy as np

CATEGORIES_CGU = {
    0: "revendeurs_ciment_et_denrees_alimentaires",
    1: "autres_producteurs_et_revendeurs",
    2: "prestataires_service",
}


def _cgu(parameters, period):
    return parameters(period).prelevements_obligatoires.impots_directs.cgu


def contribution_globale_unique_2013(categorie_cgu, revenu_non_salarie_brut, parameters, period):
    """CGU = max(barème marginal, minimum) si le revenu brut est positif."""
    cgu = _cgu(parameters, period)
    montant = np.zeros_like(revenu_non_salarie_brut, dtype=float)
    for code, nom in CATEGORIES_CGU.items():
        selection = (categorie_cgu == code) & (revenu_non_salarie_brut > 0)
        bareme = cgu.taux[nom].calc(revenu_non_salarie_brut)
        montant += selection * np.maximum(bareme, cgu.minimum[nom])
    return montant


def revenu_non_salarie_brut_2013(categorie_cgu, revenu_non_salarie, parameters, period):
    """Inverse de ``brut - CGU(brut)``.

    Pour un revenu net positif : brut = max(net + minimum, inverse du barème marginal (net)). Tant que le
    minimum l'emporte, brut = net + minimum ; au-delà, le barème marginal donne brut >= net + minimum. Un revenu
    net nul ou négatif, ou un non-assujetti, est rendu tel quel.
    """
    cgu = _cgu(parameters, period)
    brut = np.array(revenu_non_salarie, dtype=float)
    for code, nom in CATEGORIES_CGU.items():
        selection = (categorie_cgu == code) & (revenu_non_salarie > 0)
        inverse = cgu.taux[nom].inverse().calc(revenu_non_salarie)
        brut_categorie = np.maximum(revenu_non_salarie + cgu.minimum[nom], inverse)
        brut = np.where(selection, brut_categorie, brut)
    return brut
