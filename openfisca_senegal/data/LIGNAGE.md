# Lignage des fichiers TaxIneq de l'ESPS 2011

Statuts : `verifiee` = strictement égale à l'oracle ; `arrondi` = égale à l'oracle au bruit d'arrondi près ; `conditionnelle` = égale à l'oracle conditionnellement à des valeurs reprises de l'oracle ; `non_verifiee` = sans comparaison possible.

## TaxeIneq_inc_harm_SEN.dta

verifiee : 34, arrondi : 2.

| colonne | statut | entrées | étape | cibles | script de départ | précision |
|---|---|---|---|---|---|---|
| `hh_id` | verifiee | ESPS.individus:a07b, ESPS.individus:a08 | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:household_id | 03-prepare-data-sen/3b-gen-inc-data.do:591 |  |
| `pers_id` | verifiee | ESPS.individus:numpers | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:person_id | 03-prepare-data-sen/3b-gen-inc-data.do:592 |  |
| `pond_i` | verifiee | ESPS.individus:poids3_a | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:person_weight | 03-prepare-data-sen/3b-gen-inc-data.do:425 |  |
| `cov_m_region` | verifiee | ESPS.individus:reg | `openfisca_senegal.data.revenus:construire_revenus` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:710 |  |
| `cov_m_taille` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:432 |  |
| `cov_m_urbain_rural` | verifiee | ESPS.menages:milieu | `openfisca_senegal.data.revenus:donnees_menage` | openfisca-ceq-afrique-ouest:urbain | 03-prepare-data-sen/3b-gen-inc-data.do:705 |  |
| `cov_m_conso` | arrondi |  | `openfisca_senegal.data.revenus:construire_revenus` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:623 | tolérance relative 2e-07; somme des dépenses non durables du fichier de consommation |
| `cov_m_conso_inclu_equipement` | arrondi |  | `openfisca_senegal.data.revenus:construire_revenus` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:625 | tolérance relative 2e-07 |
| `cov_i_age` | verifiee | ESPS.individus:b3 | `openfisca_senegal.data.revenus:lire_individus` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:679 |  |
| `cov_i_sexe` | verifiee | ESPS.individus:b2 | `openfisca_senegal.data.revenus:covariables_individu` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:693 |  |
| `cov_i_lien_cm` | verifiee | ESPS.individus:b1 | `openfisca_senegal.data.revenus:covariables_individu` | openfisca-ceq-afrique-ouest:household_role_index | 03-prepare-data-sen/3b-gen-inc-data.do:413 |  |
| `cov_i_statut_matrimonial` | verifiee | ESPS.individus:b4 | `openfisca_senegal.data.revenus:covariables_individu` | openfisca-ceq-afrique-ouest:statut_marital | 03-prepare-data-sen/3b-gen-inc-data.do:533 |  |
| `cov_i_classe_frequente` | verifiee | ESPS.individus:c9 | `openfisca_senegal.data.revenus:covariables_individu` | openfisca-ceq-afrique-ouest:eleve_enseignement_niveau | 03-prepare-data-sen/3b-gen-inc-data.do:566 |  |
| `cov_i_type_ecole` | verifiee | ESPS.individus:c10 | `openfisca_senegal.data.revenus:covariables_individu` | openfisca-ceq-afrique-ouest:eleve_enseignement_public | 03-prepare-data-sen/3b-gen-inc-data.do:579 |  |
| `cov_i_cadre` | verifiee | ESPS.individus:e12 | `openfisca_senegal.data.revenus:covariables_individu` | openfisca-ceq-afrique-ouest:cadre | 03-prepare-data-sen/3b-gen-inc-data.do:701 |  |
| `cov_i_no_pere` | verifiee | ESPS.individus:b9, ESPS.individus:b10 | `openfisca_senegal.data.revenus:numeros_des_parents` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:42 |  |
| `cov_i_no_mere` | verifiee | ESPS.individus:b11, ESPS.individus:b12 | `openfisca_senegal.data.revenus:numeros_des_parents` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:58 |  |
| `cov_i_secteur_publique_prive` | verifiee | ESPS.individus:e12, ESPS.individus:e10, ESPS.individus:e13_1, ESPS.individus:e18a, ESPS.individus:e19, ESPS.individus:e20 | `openfisca_senegal.data.revenus:secteurs` | openfisca-ceq-afrique-ouest:secteur_public | 03-prepare-data-sen/3b-gen-inc-data.do:138 |  |
| `cov_i_secteur_formel_informel` | verifiee | ESPS.individus:e13_1 | `openfisca_senegal.data.revenus:secteurs` | openfisca-ceq-afrique-ouest:secteur_formel | 03-prepare-data-sen/3b-gen-inc-data.do:147 |  |
| `cov_i_secteur_calage` | verifiee | ESPS.individus:e20 | `openfisca_senegal.data.revenus:secteurs` | openfisca-ceq-afrique-ouest:secteur_calage | 03-prepare-data-sen/3b-gen-inc-data.do:184 |  |
| `cov_i_secteur_activite` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:secteur_activite | 03-prepare-data-sen/3b-gen-inc-data.do:469 |  |
| `cov_i_categorie_CGU` | verifiee | ESPS.individus:e24i | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:categorie_cgu | 03-prepare-data-sen/3b-gen-inc-data.do:477 |  |
| `cov_i_taxe_Ntaxe` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | (non lue) | 03-prepare-data-sen/3b-gen-inc-data.do:697 |  |
| `rev_i_salaires_formels` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:salaire | 03-prepare-data-sen/3b-gen-inc-data.do:436 |  |
| `rev_i_salaires_informels` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:revenu_informel_salarie | 03-prepare-data-sen/3b-gen-inc-data.do:250 |  |
| `rev_i_independants_taxe` | verifiee | ESPS.individus:e24i | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:revenu_non_salarie | 03-prepare-data-sen/3b-gen-inc-data.do:495 |  |
| `rev_i_independants_Ntaxe` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:revenu_informel_non_salarie | 03-prepare-data-sen/3b-gen-inc-data.do:499 |  |
| `rev_i_agricoles` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:revenu_agricole | 03-prepare-data-sen/3b-gen-inc-data.do:244 |  |
| `rev_i_locatifs` | verifiee | ESPS.individus:fr1, ESPS.individus:fr2a | `openfisca_senegal.data.revenus:revenus_hors_emploi` | openfisca-ceq-afrique-ouest:revenu_locatif | 03-prepare-data-sen/3b-gen-inc-data.do:211 |  |
| `rev_i_pensions` | verifiee | ESPS.individus:fr1, ESPS.individus:fr2a | `openfisca_senegal.data.revenus:revenus_hors_emploi` | openfisca-ceq-afrique-ouest:pension_retraite | 03-prepare-data-sen/3b-gen-inc-data.do:207 |  |
| `rev_i_autres_revenus_capital` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:autres_revenus_du_capital | 03-prepare-data-sen/3b-gen-inc-data.do:668 |  |
| `rev_i_autres` | verifiee | ESPS.individus:e14b, ESPS.individus:d5 | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:other_income | 03-prepare-data-sen/3b-gen-inc-data.do:670 |  |
| `rev_i_autres_transferts` | verifiee | ESPS.individus:ftr2, ESPS.individus:ftr7, ESPS.individus:ftr8 | `openfisca_senegal.data.revenus:transferts_recus` | openfisca-ceq-afrique-ouest:gifts_sales_durables | 03-prepare-data-sen/3b-gen-inc-data.do:672 |  |
| `rev_i_transferts_publics` | verifiee | ESPS.individus:c12 | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:direct_transfers | 03-prepare-data-sen/3b-gen-inc-data.do:674 |  |
| `rev_i_autoconsommation` | verifiee | ESPS.menages:I8_ | `openfisca_senegal.data.revenus:donnees_menage` | openfisca-ceq-afrique-ouest:autoconsumption | 03-prepare-data-sen/3b-gen-inc-data.do:519 |  |
| `rev_i_loyers_imputes` | verifiee |  | `openfisca_senegal.data.revenus:construire_revenus` | openfisca-ceq-afrique-ouest:imputed_rent | 03-prepare-data-sen/3b-gen-inc-data.do:666 | loyer imputé : produit 143 du fichier de consommation, réparti par tête |

## TaxeIneq_prdt_SEN.dta

verifiee : 4, arrondi : 1.

| colonne | statut | entrées | étape | cibles | script de départ | précision |
|---|---|---|---|---|---|---|
| `hh_id` | verifiee |  | `openfisca_senegal.data.consommation:depenses_brutes` | (non lue) | 03-prepare-data-sen/3a-gen-cons-data.do:90 |  |
| `prod_id` | verifiee |  | `openfisca_senegal.data.consommation:depenses_brutes` | (non lue) | 03-prepare-data-sen/3a-gen-cons-data.do:88 |  |
| `depense` | arrondi |  | `openfisca_senegal.data.consommation:depenses_brutes` | (non lue) | 03-prepare-data-sen/3a-gen-cons-data.do:85 | tolérance relative 2e-07; 409 lignes sur 281 395 au bruit de la simple précision (<= 0,0625 FCFA) |
| `label` | verifiee |  | `openfisca_senegal.data.consommation:construire_consommation` | (non lue) | 03-prepare-data-sen/3a-gen-cons-data.do:94 |  |
| `durable` | verifiee |  | `openfisca_senegal.data.consommation:construire_consommation` | (non lue) | 03-prepare-data-sen/3a-gen-cons-data.do:690 |  |
