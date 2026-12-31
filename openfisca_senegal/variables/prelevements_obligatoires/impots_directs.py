from numpy import (
    clip,
    floor_divide,
)
from openfisca_core.model_api import *

from openfisca_senegal.cgu import contribution_globale_unique_2013
from openfisca_senegal.entities import *

# Nombre de parts → suffixe des feuilles de reductions_pour_charge_de_famille.{taux,minimum,maximum}.
PARTS_REDUCTION_FAMILLE = [
    (1, "1"),
    (1.5, "1_5"),
    (2, "2"),
    (2.5, "2_5"),
    (3, "3"),
    (3.5, "3_5"),
    (4, "4"),
    (4.5, "4_5"),
    (5, "5"),
]


class nombre_de_parts(Variable):
    value_type = float
    entity = Person
    label = "Nombre de parts"
    definition_period = YEAR

    def formula(individu, period, parameters):
        nombre_de_parts_par_enfant = parameters(period).nombre_de_parts.par_enfant
        limite_nombre_de_parts = parameters(period).nombre_de_parts.limite_max
        repartition_marie_conjoint = parameters(period).nombre_de_parts.repartition_marie_conjoint
        veuf_avec_enfant = parameters(period).nombre_de_parts.veuf_avec_enfant

        marie = individu("marie", period)
        veuf = individu("veuf", period)
        nombre_enfants = individu("nombre_enfants", period)
        parts_enfant_veuf = veuf * veuf_avec_enfant * min_(1, nombre_enfants)

        nombre_de_parts_enfants = nombre_enfants * nombre_de_parts_par_enfant + parts_enfant_veuf
        conjoint_a_des_revenus = individu("conjoint_a_des_revenus", period)
        nombre_de_parts_conjoint = marie * repartition_marie_conjoint * (1 + not_(conjoint_a_des_revenus))

        nombre_de_parts = 1 + nombre_de_parts_conjoint + nombre_de_parts_enfants

        return min_(limite_nombre_de_parts, nombre_de_parts)


class impot_avant_reduction_famille(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu avant réduction pour charges de famille (revenus de 2013 et après)"

    # Revenus de 2013 et après : droit progressif du CGI 2012 (art. 168 b, 164.1, 172), calculé sur
    # salaire_imposable (brut moins cotisations salariales) et pension_retraite_brut, comme le reste de la cascade.
    # Jusqu'à 0.20, cette variable lisait les montants d'enquête salaire et pension_retraite avec des abattements
    # écrits en dur (mêmes valeurs que les paramètres, mais abattement de pension non borné à la pension).
    def formula_2013_01_01(individu, period):
        return individu("droit_progressif", period)


class reduction_impots_pour_charge_famille(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR

    # Réductions pour charges de famille du CGI 2012 (art. 174) ; avant 2013, le barème par part de l'ancien CGI
    # tenait compte de la famille et la réduction est nulle (paramètres définis à partir du 2013-01-01).
    def formula_2013_01_01(individu, period, legislation):
        impot_avant_reduction_famille = individu("impot_avant_reduction_famille", period)

        nombre_de_parts = individu("nombre_de_parts", period)
        reductions_pour_charge_de_famille = legislation(
            period
        ).prelevements_obligatoires.impots_directs.reductions_pour_charge_de_famille

        # Une feuille par nombre de parts (1 à 5, par demi-part) dans chacun des nœuds taux,
        # minimum et maximum ; un nombre de parts hors de cette liste ne donne aucune réduction.
        def selon_parts(noeud):
            return sum(
                (nombre_de_parts == parts) * getattr(noeud, f"parts_{cle}") for parts, cle in PARTS_REDUCTION_FAMILLE
            )

        taux = selon_parts(reductions_pour_charge_de_famille.taux)
        minimum = selon_parts(reductions_pour_charge_de_famille.minimum)
        maximum = selon_parts(reductions_pour_charge_de_famille.maximum)

        reduction_impot = clip(impot_avant_reduction_famille * taux, a_min=minimum, a_max=maximum)
        return reduction_impot


class impot_revenus(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR

    # Revenus d'avant 2013 : droit proportionnel + droit progressif (reprise de la branche ceq).
    def formula_2007_01_01(individu, period):
        droit_proportionnel = individu("droit_proportionnel", period)
        droit_progressif = individu("droit_progressif", period)
        return droit_proportionnel + droit_progressif

    # Revenus de 2013 et après : formule de la branche master, inchangée.
    def formula_2013_01_01(individu, period):
        impot_avant_reduction_famille = individu("impot_avant_reduction_famille", period)
        reduction_impots_pour_charge_famille = individu("reduction_impots_pour_charge_famille", period)
        impot_apres_reduction_famille = impot_avant_reduction_famille - reduction_impots_pour_charge_famille
        return max_(0, impot_apres_reduction_famille)


class categorie_cgu(Variable):
    """Catégorie de contribution globale unique (CGU) de l'indépendant, variable d'entrée.

    Codage : 0 = commerçants et producteurs A (revendeurs de ciment et de denrées alimentaires) ;
    1 = autres commerçants ou revendeurs (B) ; 2 = prestataires de services ; -1 (défaut) = hors CGU.

    Convention (décision Q217 a de l'auteur, 27/12/2026 ; openfisca-ceq-afrique-ouest#58 et #63) :
    l'éligibilité à la CGU n'est pas calculée par le modèle. Aucune règle d'éligibilité (seuil de
    chiffre d'affaires du CGI) n'est codée : la catégorie est une entrée, lue dans l'enquête par la
    chaîne CEQ (``cov_i_categorie_CGU``) sans recalcul. Une valeur manquante vaut -1, donc hors CGU.
    """

    value_type = int
    entity = Person
    default_value = -1
    definition_period = YEAR
    label = "Catégorie CGU de l'individu (entrée : 0 commerce A, 1 commerce B, 2 services, -1 hors CGU)"


class contribution_globale_unique(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Contribution globale unique"

    def formula_2013_01_01(individu, period, parameters):
        # Barème marginal (taux unique à partir de 2020) et minimum de perception : voir openfisca_senegal.cgu.
        categorie_cgu = individu("categorie_cgu", period)
        revenu_non_salarie_brut = individu("revenu_non_salarie_brut", period)
        return contribution_globale_unique_2013(categorie_cgu, revenu_non_salarie_brut, parameters, period)

    def formula_2007_01_01(individu, period, parameters):
        categorie_cgu = individu("categorie_cgu", period)
        revenu_non_salarie = individu("revenu_non_salarie_brut", period)
        cgu = parameters(period).prelevements_obligatoires.impots_directs.cgu.montants
        montant_revendeurs_ciment_et_denrees_alimentaires = cgu.revendeurs_ciment_et_denrees_alimentaires
        montant_autres_producteurs_et_revendeurs = cgu.autres_producteurs_et_revendeurs
        montant_prestataires_service = cgu.prestataires_service
        montant = (
            (categorie_cgu == 0) * montant_revendeurs_ciment_et_denrees_alimentaires.calc(revenu_non_salarie)
            + (categorie_cgu == 1) * montant_autres_producteurs_et_revendeurs.calc(revenu_non_salarie)
            + (categorie_cgu == 2) * montant_prestataires_service.calc(revenu_non_salarie)
        )
        return montant


class eligible_reduction_artisan(Variable):
    value_type = bool
    entity = Person
    default_value = True
    definition_period = YEAR
    label = "Bénéficie de la réduction de 15 % du revenu imposable (artisans, ouvriers à façon, adhérents d'un CGA)"
    reference = [
        "Loi n° 2012-31 du 31 décembre 2012 portant Code général des impôts (J.O. n° 6706 du 31-12-2012), art. 172",
    ]
    documentation = """
    CGI 2012, art. 172 : réduction de 15 % du revenu imposable des ouvriers travaillant à façon chez eux,
    des artisans vendant le produit de leur travail et des contribuables du réel simplifié adhérents d'un
    centre de gestion agréé. Vrai par défaut : reproduit la branche ceq, qui l'appliquait à tous les
    bénéfices non salariaux, faute de pouvoir repérer ces contribuables dans les enquêtes.
    """


class droit_progressif(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu - droit progressif"

    def formula_2013_01_01(individu, period, parameters):
        abattement = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        abattement_salaire_max = parameters(period).prelevements_obligatoires.impots_directs.abattement_salaire_max
        salaire = individu("salaire_imposable", period, options=[ADD])
        salaire_abattement = min_(abattement.abattement_salaire * salaire, abattement_salaire_max)
        salaire_imposable = salaire - salaire_abattement

        pension_retraite_brut = individu("pension_retraite_brut", period, options=[ADD])
        abattement_retraite_min = parameters(period).prelevements_obligatoires.impots_directs.abattement_retraite_min
        pension_abbattement = max_(pension_retraite_brut * abattement.abattement_retraite, abattement_retraite_min)
        retraite_imposable = max_(0, pension_retraite_brut - pension_abbattement)
        benefices_non_salarie = individu("benefices_non_salarie", period, options=[ADD])
        eligible_reduction_artisan = individu("eligible_reduction_artisan", period)
        benefice_abattement = benefices_non_salarie * abattement.abattement_benefice * eligible_reduction_artisan
        benefices_imposable = benefices_non_salarie - benefice_abattement
        revenus_arrondis = floor_divide(salaire_imposable + retraite_imposable + benefices_imposable, 1000) * 1000
        revenus_imposable = max_(0, revenus_arrondis)
        bareme_impot_progressif = parameters(period).prelevements_obligatoires.impots_directs.bareme_impot_progressif
        return bareme_impot_progressif.calc(revenus_imposable)

    def formula_2007_01_01(individu, period, parameters):
        abattements = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        nombre_de_parts = individu("nombre_de_parts", period)
        salaire = individu("salaire_imposable", period)
        # On suppose qu'on est au régime de la retenue à la source
        salaire_imposable = salaire * (1 - abattements.abattement_salaire) * (1 - abattements.abattement_forfaitaire)
        pension_retraite_brut = individu("pension_retraite_brut", period)
        abattement_retraite_min = parameters(period).prelevements_obligatoires.impots_directs.abattement_retraite_min
        pension_abbattement = max_(pension_retraite_brut * abattements.abattement_retraite, abattement_retraite_min)
        retraite_imposable = max_(0, pension_retraite_brut - pension_abbattement)
        # revenus_arrondis = floor_divide(
        #     salaire_imposable + retraite_imposable,
        #     1000
        #     ) * 1000

        revenus_arrondis = salaire_imposable + retraite_imposable
        bareme_impot_progressif = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_progressif_par_part
        return nombre_de_parts * bareme_impot_progressif.calc(revenus_arrondis / nombre_de_parts)


class droit_progressif_salaire(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu - droit progressif"

    def formula_2013_01_01(individu, period, parameters):
        abattement = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        abattement_salaire_max = parameters(period).prelevements_obligatoires.impots_directs.abattement_salaire_max
        salaire = individu("salaire_imposable", period, options=[ADD])
        salaire_abattement = min_(abattement.abattement_salaire * salaire, abattement_salaire_max)
        salaire_imposable = salaire - salaire_abattement

        revenus_arrondis = floor_divide(salaire_imposable, 1000) * 1000
        revenus_imposable = max_(0, revenus_arrondis)
        bareme_impot_progressif = parameters(period).prelevements_obligatoires.impots_directs.bareme_impot_progressif
        return bareme_impot_progressif.calc(revenus_imposable)

    def formula_2007_01_01(individu, period, parameters):
        abattements = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        nombre_de_parts = individu("nombre_de_parts", period)
        salaire = individu("salaire_imposable", period)
        # On suppose qu'on est au régime de la retenue à la source
        salaire_imposable = salaire * (1 - abattements.abattement_salaire) * (1 - abattements.abattement_forfaitaire)
        # revenus_arrondis = floor_divide(
        #     salaire_imposable,
        #     1000
        #     ) * 1000
        revenus_arrondis = salaire_imposable
        bareme_impot_progressif = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_progressif_par_part
        return nombre_de_parts * bareme_impot_progressif.calc(revenus_arrondis / nombre_de_parts)


class droit_progressif_pension_retraite(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu - droit progressif"

    def formula_2013_01_01(individu, period, parameters):
        pension_retraite_brut = individu("pension_retraite_brut", period, options=[ADD])
        abattement = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        abattement_retraite_min = parameters(period).prelevements_obligatoires.impots_directs.abattement_retraite_min
        pension_abbattement = max_(pension_retraite_brut * abattement.abattement_retraite, abattement_retraite_min)
        retraite_imposable = max_(0, pension_retraite_brut - pension_abbattement)
        revenus_arrondis = floor_divide(retraite_imposable, 1000) * 1000
        revenus_imposable = max_(0, revenus_arrondis)
        bareme_impot_progressif = parameters(period).prelevements_obligatoires.impots_directs.bareme_impot_progressif
        return bareme_impot_progressif.calc(revenus_imposable)

    def formula_2007_01_01(individu, period, parameters):
        abattements = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        nombre_de_parts = individu("nombre_de_parts", period)
        pension_retraite_brut = individu("pension_retraite_brut", period)
        abattement_retraite_min = parameters(period).prelevements_obligatoires.impots_directs.abattement_retraite_min
        pension_abbattement = max_(pension_retraite_brut * abattements.abattement_retraite, abattement_retraite_min)
        retraite_imposable = max_(0, pension_retraite_brut - pension_abbattement)
        # revenus_arrondis = floor_divide(
        #     retraite_imposable,
        #     1000
        #     ) * 1000
        revenus_arrondis = retraite_imposable
        bareme_impot_progressif = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_progressif_par_part
        return nombre_de_parts * bareme_impot_progressif.calc(revenus_arrondis / nombre_de_parts)


class droit_proportionnel(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu - droit proportionnel"
    end = "2012-12-31"

    def formula(individu, period, parameters):
        return individu("droit_proportionnel_salaire", period) + individu("droit_proportionnel_autres_revenus", period)


class droit_proportionnel_autres_revenus(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu - droit proportionnel sur les revenus autres que le salaire"
    end = "2012-12-31"

    def formula(individu, period, parameters):
        bareme_impot_proportionnel = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_proportionnel
        revenu_foncier_brut = individu("revenu_foncier_brut", period)
        actions_interets = individu("actions_interets", period)
        obligations = individu("obligations", period)
        lots = individu("lots", period)
        jetons_et_autres_remunerations = individu("jetons_et_autres_remunerations", period)
        produits_des_comptes = individu("produits_des_comptes", period)
        return (
            bareme_impot_proportionnel.revenus_fonciers * revenu_foncier_brut
            + bareme_impot_proportionnel.actions_interets * actions_interets
            + bareme_impot_proportionnel.obligations * obligations
            + bareme_impot_proportionnel.lots * lots
            + bareme_impot_proportionnel.jetons_et_autres_remunerations * jetons_et_autres_remunerations
            + bareme_impot_proportionnel.produits_des_comptes * produits_des_comptes
        )


class droit_proportionnel_salaire(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Impôt sur le revenu - droit proportionnel sur les salaires"
    end = "2012-12-31"

    def formula(individu, period, parameters):
        bareme_impot_proportionnel = parameters(
            period
        ).prelevements_obligatoires.impots_directs.bareme_impot_proportionnel
        abattements = parameters(period).prelevements_obligatoires.impots_directs.abattement_proportionnel
        salaire_abattu = individu("salaire_imposable", period) * (1 - abattements.abattement_salaire)
        salaires_au_dela_du_seuil = max_(salaire_abattu - bareme_impot_proportionnel.seuil_imposabilite, 0)
        return bareme_impot_proportionnel.salaires_imposables * salaires_au_dela_du_seuil


class impot_revenu(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    label = "Impôt sur le revenu par le ménage"

    def formula(household, period):
        # Depuis le CGI 2012, la CGF tient lieu d'impôt sur les revenus fonciers des personnes physiques (art. 74).
        impot_revenus = household.members("impot_revenus", period)
        contribution_globale_fonciere = household.members("contribution_globale_fonciere", period)
        return household.sum(impot_revenus) + household.sum(contribution_globale_fonciere)


class contribution_globale_fonciere(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Contribution globale foncière (CGF ; CGI 2012, art. 74 à 82)"
    reference = "https://www.vie-publique.sn/docs/0f92e56e-183c-4368-9316-c5d289d1e91e/JO-6706-du-31-decembre-2012.pdf"

    def formula_2013_01_01(individu, period, parameters):
        # Taux (2013) ou fraction (2018) de la catégorie appliqué à tout le revenu foncier brut, minimum de
        # perception. Au-delà du plafond : régime du revenu net foncier (art. 66 à 68), non modélisé (impôt nul).
        # Depuis 2018 le régime est sur option (art. 75 nouveau) ; de 2013 à 2017, option de sortie (art. 77) :
        # tous les contribuables éligibles sont supposés relever de la CGF.
        revenu_foncier_brut = individu("revenu_foncier_brut", period)
        cgf = parameters(period).prelevements_obligatoires.impots_directs.cgf
        eligible = (revenu_foncier_brut > 0) * (revenu_foncier_brut <= cgf.plafond)
        return eligible * max_(cgf.bareme.calc(revenu_foncier_brut) * revenu_foncier_brut, cgf.montant_minimum)


class salaire_net_a_payer(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Salaire net à payer"

    def formula(person, period, parameters):
        salaire_imposable = person("salaire_imposable", period)
        droit_progressif_salaire = person("droit_progressif_salaire", period)
        droit_proportionnel_salaire = person("droit_proportionnel_salaire", period)
        return (salaire_imposable - droit_proportionnel_salaire - droit_progressif_salaire) * (salaire_imposable > 0)


class pension_net_a_payer(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Salaire net à payer"

    def formula(person, period, parameters):
        pension_retraite_imposable = person("pension_retraite_brut", period)
        droit_progressif_pension_retraite = person("droit_progressif_pension_retraite", period)
        return (pension_retraite_imposable - droit_progressif_pension_retraite) * (pension_retraite_imposable > 0)
