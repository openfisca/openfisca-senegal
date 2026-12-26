import numpy as np
from openfisca_core.model_api import *
from openfisca_core.taxscales import MarginalRateTaxScale

from openfisca_senegal.cgu import revenu_non_salarie_brut_2013
from openfisca_senegal.cotisations import bareme_maladie, bareme_retraite_cadres, bareme_retraite_ipres
from openfisca_senegal.entities import *


class autres_revenus_du_capital_brut(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Revenu des capitaux brut"

    # Pas valable après 2013
    def formula(individu, period, parameters):
        autres_revenus_du_capital = individu("autres_revenus_du_capital", period)
        bareme_impot_proportionnel = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_proportionnel
        taux_imposition_commun = bareme_impot_proportionnel.produits_des_comptes
        return autres_revenus_du_capital / (1 - taux_imposition_commun)


class revenu_foncier_brut(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Revenu locatif (foncier) brut"

    def formula(individu, period, parameters):
        # Ancien CGI, art. 111-I-2 : droit proportionnel de 20 % sur le revenu net foncier.
        revenu_locatif = individu("revenu_locatif", period)
        bareme_impot_proportionnel = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_proportionnel
        return revenu_locatif / (1 - bareme_impot_proportionnel.revenus_fonciers)

    def formula_2013_01_01(individu, period, parameters):
        # CGI 2012 (loi n° 2012-31) : plus de droit proportionnel sur les revenus fonciers
        # (paramètre revenus_fonciers nul au 2013-01-01) ; rien n'est retenu à la source, le
        # revenu locatif observé est le revenu brut.
        return individu("revenu_locatif", period)


class revenu_non_salarie_brut(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Revenu non salarie brut"

    def formula_2013_01_01(individu, period, parameters):
        # Inversion du barème marginal et du minimum de perception : voir openfisca_senegal.cgu.
        categorie_cgu = individu("categorie_cgu", period)
        revenu_non_salarie = individu("revenu_non_salarie", period)
        return revenu_non_salarie_brut_2013(categorie_cgu, revenu_non_salarie, parameters, period)

    def formula_2007_01_01(individu, period, parameters):
        categorie_cgu = individu("categorie_cgu", period)
        revenu_non_salarie = individu("revenu_non_salarie", period)
        cgu = parameters(period).prelevements_obligatoires.impots_directs.cgu.montants

        montant_revendeurs_ciment_et_denrees_alimentaires = cgu.revendeurs_ciment_et_denrees_alimentaires
        montant_autres_producteurs_et_revendeurs = cgu.autres_producteurs_et_revendeurs
        montant_prestataires_service = cgu.prestataires_service
        revenu_non_salarie_brut = (
            (categorie_cgu == -1) * revenu_non_salarie
            + (categorie_cgu == 0)
            * inverse_amount_tax_scale(montant_revendeurs_ciment_et_denrees_alimentaires, revenu_non_salarie)
            + (categorie_cgu == 1)
            * inverse_amount_tax_scale(montant_autres_producteurs_et_revendeurs, revenu_non_salarie)
            + (categorie_cgu == 2) * inverse_amount_tax_scale(montant_prestataires_service, revenu_non_salarie)
        )
        inverse_amount_tax_scale(montant_revendeurs_ciment_et_denrees_alimentaires, revenu_non_salarie)

        return revenu_non_salarie_brut


class pension_retraite_brut(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR

    # À partir de 2013 (CGI 2012) : pension nette = pension brute P - droit progressif (art. 173) sur
    # P - max(40 % x P, 1 800 000 F) (art. 164.1), inversé exactement par un barème marginal équivalent
    # (`bareme_impot_pension_2013`). Comme pour le salaire, on inverse la pension nette à payer
    # (`pension_net_a_payer`), seule, sans les réductions pour charges de famille. Jusqu'à 0.29.17 la formule
    # rendait 0 (pensions nulles sur l'EHCVM 2021). En calcul direct (inversion=False), la pension brute se saisit.
    def formula_2013_01_01(individu, period, parameters):
        pension_retraite = individu("pension_retraite", period)
        impots_directs = parameters(period).prelevements_obligatoires.impots_directs
        bareme = bareme_impot_pension_2013(
            impots_directs.bareme_impot_progressif,
            impots_directs.abattement_proportionnel.abattement_retraite,
            impots_directs.abattement_retraite_min,
        )
        return bareme.inverse().calc(pension_retraite) * (pension_retraite > 0)

    def formula_2007_01_01(individu, period, parameters):
        # Valable entre 20007 et avant la réforme de 2013
        nombre_de_parts = individu("nombre_de_parts", period)
        pension_retraite = individu("pension_retraite", period)

        nombre_de_parts_values = np.unique(nombre_de_parts)
        pension_retraite_brut = 0
        for nombre_de_parts_value in nombre_de_parts_values:
            bareme = compute_bareme_retraite(parameters, period, nombre_de_parts_value)
            pension_retraite_brut += (
                (nombre_de_parts == nombre_de_parts_value)
                * nombre_de_parts
                * bareme.inverse().calc(pension_retraite / nombre_de_parts)
            )

        return pension_retraite_brut * (pension_retraite > 0)


def compute_bareme_retraite(parameters, period, nombre_de_parts_value):
    impots_directs = parameters(period).prelevements_obligatoires.impots_directs
    # Appelée par la formule d'avant 2013 : barème par part de l'ancien CGI (art. 112).
    bareme = impots_directs.bareme_impot_progressif_par_part.copy()
    abattement_retraite = impots_directs.abattement_proportionnel.abattement_retraite
    abattement_retraite_min = impots_directs.abattement_retraite_min / nombre_de_parts_value
    # abattement_retraite_min matches first threshold
    adjusted_bareme = MarginalRateTaxScale()
    adjusted_bareme.add_bracket(0, 0)
    facteur_abattement = 1 - abattement_retraite
    previous_rate = None
    first_to_cross = "not yet"
    for rate, threshold in zip(bareme.rates, bareme.thresholds):
        if rate == 0:
            continue
        if threshold * abattement_retraite < abattement_retraite_min:
            adjusted_bareme.add_bracket(
                threshold=threshold + abattement_retraite_min,
                rate=rate,
            )

    for threshold in adjusted_bareme.thresholds.copy():
        if threshold > abattement_retraite_min / abattement_retraite:
            delete_bracket_matching_threshold(adjusted_bareme, threshold)

    for rate, threshold in zip(bareme.rates, bareme.thresholds):
        if rate == 0:
            continue
        if threshold / facteur_abattement > (abattement_retraite_min / abattement_retraite):
            first_to_cross = "yes" if (first_to_cross == "not yet") else "already"
            adjusted_bareme.add_bracket(
                threshold=threshold / facteur_abattement,
                rate=rate * facteur_abattement,
            )

        if first_to_cross == "yes":
            adjusted_bareme.add_bracket(
                threshold=abattement_retraite_min / abattement_retraite,
                rate=previous_rate * facteur_abattement,
            )

        previous_rate = rate

    return adjusted_bareme


def delete_bracket_matching_threshold(tax_scale, threshold):
    index = tax_scale.thresholds.index(threshold)
    del tax_scale.thresholds[index]
    del tax_scale.rates[index]


class salaire_brut(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Salaire brut"

    def formula(individu, period, parameters):
        # Valable entre 20007 et avant la réforme de 2013
        salaire = individu("salaire", period)
        est_cadre = individu("est_cadre", period)
        impots_directs = parameters(period).prelevements_obligatoires.impots_directs
        # Barème par part de l'ancien CGI (art. 112) avant 2013, barème de l'art. 173 ensuite.
        bareme = (
            impots_directs.bareme_impot_progressif_par_part
            if period.start.year < 2013
            else impots_directs.bareme_impot_progressif
        ).copy()
        abattements = impots_directs.abattement_proportionnel
        # On suppose qu'on est au régime de la retenue à la source
        facteur_abattements = (1 - abattements.abattement_salaire) * (1 - abattements.abattement_forfaitaire)
        bareme.multiply_rates(facteur_abattements)
        bareme.multiply_thresholds(1 / facteur_abattements)

        taux_impot_proportionnel = impots_directs.bareme_impot_proportionnel.salaires_imposables
        seuil_imposabilite = impots_directs.bareme_impot_proportionnel.seuil_imposabilite

        bareme_droit_proportionnel = MarginalRateTaxScale()
        bareme_droit_proportionnel.add_bracket(0, 0)
        bareme_droit_proportionnel.add_bracket(
            threshold=seuil_imposabilite / (1 - abattements.abattement_salaire),
            rate=taux_impot_proportionnel * (1 - abattements.abattement_salaire),
        )
        bareme.add_tax_scale(bareme_droit_proportionnel)
        salaire_imposable = bareme.inverse().calc(salaire)

        retraite = bareme_retraite_ipres(parameters, period, "salarial")
        sante = bareme_maladie(parameters, period, "salarie")
        retraite_complementaire = bareme_retraite_cadres(parameters, period, "salarial")
        prelevements_sociaux = retraite.copy()
        prelevements_sociaux.add_tax_scale(sante)
        prelevements_sociaux_cadre = prelevements_sociaux.copy()
        prelevements_sociaux_cadre.add_tax_scale(retraite_complementaire)
        salaire_brut = 12 * (
            not_(est_cadre) * prelevements_sociaux.inverse().calc(salaire_imposable / 12)
            + est_cadre * prelevements_sociaux_cadre.inverse().calc(salaire_imposable / 12)
        )
        return salaire_brut * (salaire > 0)

    def formula_2013_01_01(individu, period, parameters):
        # CGI 2012 : salaire net = salaire imposable - droit progressif (art. 173) sur le salaire imposable diminué
        # de l'abattement de 30 % plafonné à 900 000 F (art. 168 b). Comme avant 2013, on inverse le salaire net à
        # payer (`salaire_net_a_payer`), sans les réductions pour charges de famille (art. 174), imputées ensuite.
        salaire = individu("salaire", period)
        est_cadre = individu("est_cadre", period)
        impots_directs = parameters(period).prelevements_obligatoires.impots_directs
        bareme_salaire = bareme_impot_salaire_2013(
            impots_directs.bareme_impot_progressif,
            impots_directs.abattement_proportionnel.abattement_salaire,
            impots_directs.abattement_salaire_max,
        )
        salaire_imposable = bareme_salaire.inverse().calc(salaire)
        prelevements_sociaux = bareme_retraite_ipres(parameters, period, "salarial")
        prelevements_sociaux.add_tax_scale(bareme_maladie(parameters, period, "salarie"))
        prelevements_sociaux_cadre = prelevements_sociaux.copy()
        prelevements_sociaux_cadre.add_tax_scale(bareme_retraite_cadres(parameters, period, "salarial"))
        salaire_brut = 12 * (
            not_(est_cadre) * prelevements_sociaux.inverse().calc(salaire_imposable / 12)
            + est_cadre * prelevements_sociaux_cadre.inverse().calc(salaire_imposable / 12)
        )
        return salaire_brut * (salaire > 0)


# helpers


def bareme_impot_salaire_2013(bareme, taux_abattement, abattement_max):
    """Barème marginal de l'impôt en fonction du salaire imposable S, impôt = bareme(S - min(taux * S, max)).

    En dessous de S* = max / taux, le revenu net d'abattement vaut (1 - taux) * S : taux et seuils du barème
    multipliés par (1 - taux) et divisés par (1 - taux) ; au-delà, il vaut S - max : seuils décalés de max. Les deux
    branches se raccordent en S*. Exact, hors arrondi au millier inférieur du revenu imposable.
    """
    facteur = 1 - taux_abattement
    seuil_plafond = abattement_max / taux_abattement
    resultat = MarginalRateTaxScale()
    for threshold, rate in zip(bareme.thresholds, bareme.rates):
        if threshold / facteur < seuil_plafond:
            resultat.add_bracket(threshold / facteur, rate * facteur)
    resultat.add_bracket(seuil_plafond, bareme.marginal_rates(np.array([seuil_plafond * facteur]))[0])
    for threshold, rate in zip(bareme.thresholds, bareme.rates):
        if threshold + abattement_max > seuil_plafond:
            resultat.add_bracket(threshold + abattement_max, rate)
    return resultat


def bareme_impot_pension_2013(bareme, taux_abattement, abattement_min):
    """Barème marginal de l'impôt en fonction de la pension brute P, impôt = bareme(P - max(taux * P, min)).

    En dessous de P* = min / taux, le revenu net d'abattement vaut P - min : seuils décalés de min ; au-delà, il
    vaut (1 - taux) * P : taux et seuils multipliés et divisés par (1 - taux). Les deux branches se raccordent en P*.
    Exact, hors arrondi au millier inférieur du revenu imposable.
    """
    facteur = 1 - taux_abattement
    seuil = abattement_min / taux_abattement
    resultat = MarginalRateTaxScale()
    resultat.add_bracket(0, 0)
    for threshold, rate in zip(bareme.thresholds, bareme.rates):
        if threshold + abattement_min < seuil:
            resultat.add_bracket(threshold + abattement_min, rate)
    resultat.add_bracket(seuil, bareme.marginal_rates(np.array([seuil * facteur]))[0] * facteur)
    for threshold, rate in zip(bareme.thresholds, bareme.rates):
        if threshold / facteur > seuil:
            resultat.add_bracket(threshold / facteur, rate * facteur)
    return resultat


def inverse_amount_tax_scale(tax_scale, net_income):
    # B = N + M(B) => B = N + M_i /. N >= S_i - M_i & N < S_(i+1) - M_(i+1)
    gross_tax_scale = tax_scale.copy()
    gross_tax_scale.thresholds = [
        max(threshold - amount, 0)  # Excluding negatove net incomes
        for (threshold, amount) in zip([0] + tax_scale.thresholds[1:], tax_scale.amounts)
    ]
    return net_income + gross_tax_scale.calc(net_income)
