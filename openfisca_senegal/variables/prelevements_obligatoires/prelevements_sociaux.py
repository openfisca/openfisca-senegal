from openfisca_core.model_api import *

from openfisca_senegal.cotisations import (
    bareme_accidents_du_travail,
    bareme_famille,
    bareme_maladie,
    bareme_retraite_cadres,
    bareme_retraite_ipres,
)
from openfisca_senegal.entities import *

# Cotisations sur le salaire brut annuel, calculées au mois (salaire brut annuel / 12), puis multipliées par 12.


class accidents_du_travail(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale accidents du travail (employeur)"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        return 12 * bareme_accidents_du_travail(parameters, period).calc(salaire_brut_annuel / 12)


class cotisations_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale employeur"

    def formula(person, period):
        return (
            person("accidents_du_travail", period)
            + person("famille", period)
            + person("retraite_employeur", period)
            + person("sante_employeur", period)
        )


class cotisations_salariales(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale salariales"

    def formula(person, period):
        return person("retraite_salarie", period) + person("sante_salarie", period)


class famille(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale prestations familiales (employeur)"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        return 12 * bareme_famille(parameters, period).calc(salaire_brut_annuel / 12)


class retraite_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale retraite (employeur)"

    def formula(person, period, parameters):
        est_cadre = person("est_cadre", period)
        salaire_brut_annuel = person("salaire_brut", period)
        return 12 * bareme_retraite_ipres(parameters, period, "patronal").calc(
            salaire_brut_annuel / 12
        ) + 12 * est_cadre * bareme_retraite_cadres(parameters, period, "patronal").calc(salaire_brut_annuel / 12)


class retraite_salarie(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale retraite (salarié)"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        est_cadre = person("est_cadre", period)
        return 12 * bareme_retraite_ipres(parameters, period, "salarial").calc(salaire_brut_annuel / 12) + (
            12 * est_cadre * bareme_retraite_cadres(parameters, period, "salarial").calc(salaire_brut_annuel / 12)
        )


class sante_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale maladie (employeur)"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        return 12 * bareme_maladie(parameters, period, "employeur").calc(salaire_brut_annuel / 12)


class sante_salarie(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Cotisation sociale maladie (salarié)"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        return 12 * bareme_maladie(parameters, period, "salarie").calc(salaire_brut_annuel / 12)


class salaire_imposable(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Salaire imposable"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        cotisations_salariales = person("cotisations_salariales", period)
        return salaire_brut_annuel - cotisations_salariales


class salaire_super_brut(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Salaire super brut"

    def formula(person, period, parameters):
        salaire_brut_annuel = person("salaire_brut", period)
        cotisations_employeur = person("cotisations_employeur", period)
        return salaire_brut_annuel + cotisations_employeur
