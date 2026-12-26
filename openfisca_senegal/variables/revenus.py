from openfisca_core.model_api import *

from openfisca_senegal.entities import *


class benefices_non_salarie(Variable):
    value_type = float
    entity = Person
    label = "Bénéfices non salarié"
    definition_period = YEAR


class conjoint_a_des_revenus(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR


class pension_retraite(Variable):
    value_type = float
    entity = Person
    label = "Pension Retraite"
    definition_period = YEAR


class salaire(Variable):
    value_type = float
    entity = Person
    label = "Salaire"
    definition_period = YEAR


class revenu_non_salarie(Variable):
    value_type = float
    entity = Person
    label = "Revenu non salarié"
    definition_period = YEAR


class salaire_brut(Variable):
    # Entrée seule ; la formule d'inversion du salaire net (openfisca_senegal.inversion) la remplace
    # dans CountryTaxBenefitSystem(inversion=True), le défaut.
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Salaires et traitements brut tirés d'une activitée formelle"


class pension_retraite_brut(Variable):
    # Entrée seule ; remplacée par la formule d'inversion (openfisca_senegal.inversion) dans
    # CountryTaxBenefitSystem(inversion=True), le défaut. Sans elle, le calcul direct (inversion=False) échouait.
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Pension de retraite brute"


class revenu_non_salarie_brut(Variable):
    # Entrée seule ; remplacée par la formule d'inversion (openfisca_senegal.inversion) dans
    # CountryTaxBenefitSystem(inversion=True), le défaut. Sans elle, le calcul direct (inversion=False) échouait.
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Revenu non salarié brut"


class revenu_foncier_brut(Variable):
    # Entrée seule ; remplacée par la formule d'inversion (openfisca_senegal.inversion) dans
    # CountryTaxBenefitSystem(inversion=True), le défaut. Sans elle, le calcul direct (inversion=False) échouait.
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Revenu foncier brut"


class autres_revenus_du_capital_brut(Variable):
    # Entrée seule ; remplacée par la formule d'inversion (openfisca_senegal.inversion) dans
    # CountryTaxBenefitSystem(inversion=True), le défaut. Sans elle, le calcul direct (inversion=False) échouait.
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Autres revenus du capital bruts"


class actions_interets(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Produits des actions, parts sociales et parts d’intérêts des sociétés civiles"


class obligations(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Obligations"


class lots(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Lots"


class jetons_et_autres_remunerations(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Autres revenus notamment les jetons de présence et autres rémunérations"


class produits_des_comptes(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Les intérêts, arrérages et autres produits des comptes de dépôts et des comptes courants"

    def formula(individu, period):
        return individu("autres_revenus_du_capital_brut", period)


class revenu_locatif(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Revenu locatif net (entrée : enquête)"


class autres_revenus_du_capital(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Autres revenus du capital nets (entrée : enquête)"
