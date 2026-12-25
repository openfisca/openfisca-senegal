import logging
import os
import warnings

from openfisca_core.taxbenefitsystems import TaxBenefitSystem

__version__ = "0.29.11"
from openfisca_senegal import entities

log = logging.getLogger(__name__)


COUNTRY_DIR = os.path.dirname(os.path.abspath(__file__))


# Our country tax and benefit class inherits from the general TaxBenefitSystem class.
# The name CountryTaxBenefitSystem must not be changed, as all tools of the OpenFisca ecosystem expect a
# CountryTaxBenefitSystem class to be exposed in the __init__ module of a country package.
class CountryTaxBenefitSystem(TaxBenefitSystem):
    CURRENCY = "FCFA"

    def __init__(self, coicop=False, inversion=True):
        # We initialize our tax and benefit system with the general constructor
        super(CountryTaxBenefitSystem, self).__init__(entities.entities)

        # We add to our tax and benefit system all the variables
        self.add_variables_from_directory(os.path.join(COUNTRY_DIR, "variables"))

        # We add to our tax and benefit system all the legislation parameters defined in the  parameters files
        param_path = os.path.join(COUNTRY_DIR, "parameters")
        self.load_parameters(param_path)
        self.legislation_country = "senegal"
        if coicop:
            # Le crochet qui ajoutait les variables de consommation COICOP via openfisca-ceq (module retiré
            # d'openfisca-ceq >= 3) ne faisait plus rien ; ces variables sont ajoutées par openfisca-ceq-afrique-ouest.
            warnings.warn(
                "Le paramètre coicop est sans effet et sera retiré ; les variables COICOP sont ajoutées par "
                "openfisca-ceq-afrique-ouest.",
                DeprecationWarning,
                stacklevel=2,
            )
        if inversion:
            # Variables de revenus bruts reconstitués à partir des revenus nets de l'enquête (branche ceq).
            from openfisca_senegal.inversion import (
                autres_revenus_du_capital_brut,
                pension_retraite_brut,
                revenu_foncier_brut,
                revenu_non_salarie_brut,
                salaire_brut,
            )

            self.update_variable(autres_revenus_du_capital_brut)
            self.update_variable(pension_retraite_brut)
            self.update_variable(revenu_foncier_brut)
            self.update_variable(revenu_non_salarie_brut)
            self.update_variable(salaire_brut)
