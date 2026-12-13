"""Barèmes de cotisations sociales, reconstitués à partir des taux et plafonds mensuels des paramètres.

Une cotisation plafonnée s'écrit comme un barème marginal à deux tranches : le taux jusqu'au plafond,
puis 0. Ce barème sert aux cotisations (``calc``) et à l'inversion du salaire net en salaire brut
(``inverse``, ``add_tax_scale``).
"""

from openfisca_core.taxscales import MarginalRateTaxScale


def bareme_cotisation(taux, plafond_mensuel):
    bareme = MarginalRateTaxScale()
    bareme.add_bracket(0, taux)
    bareme.add_bracket(plafond_mensuel, 0)
    return bareme


def prelevements_sociaux(parameters, period):
    return parameters(period).prelevements_obligatoires.prelevements_sociaux


def bareme_famille(parameters, period):
    famille = prelevements_sociaux(parameters, period).css.prestations_familiales
    return bareme_cotisation(famille.taux, famille.plafond_mensuel)


def bareme_accidents_du_travail(parameters, period):
    """Taux minimal (1 %), jusqu'au plafond des prestations familiales (même plafond CSS)."""
    css = prelevements_sociaux(parameters, period).css
    return bareme_cotisation(css.accidents_travail.taux_minimum, css.prestations_familiales.plafond_mensuel)


def bareme_retraite_ipres(parameters, period, part):
    """Régime général de l'IPRES ; ``part`` vaut « patronal » ou « salarial »."""
    regime = prelevements_sociaux(parameters, period).ipres.regime_general
    return bareme_cotisation(getattr(regime, f"taux_{part}"), regime.plafond_mensuel)


def bareme_retraite_cadres(parameters, period, part):
    """Régime complémentaire des cadres ; ``part`` vaut « patronal » ou « salarial »."""
    regime = prelevements_sociaux(parameters, period).ipres.regime_cadres
    return bareme_cotisation(getattr(regime, f"taux_{part}"), regime.plafond_mensuel)


def bareme_maladie(parameters, period, part):
    """Taux minimal de la cotisation maladie ; ``part`` vaut « employeur » ou « salarie »."""
    maladie = prelevements_sociaux(parameters, period).maladie
    return bareme_cotisation(getattr(maladie, f"taux_minimal_{part}"), maladie.plafond_mensuel)
