# Lignage des fichiers TaxIneq de l'ESPS 2011

Statuts : `verifiee` = strictement égale à l'oracle ; `arrondi` = égale à l'oracle au bruit d'arrondi près ; `conditionnelle` = égale à l'oracle conditionnellement à des valeurs reprises de l'oracle ; `non_verifiee` = portée du script source sans comparaison possible.

## TaxeIneq_inc_harm_SEN.dta

verifiee : 34, arrondi : 2.

| colonne | statut | script source | étape | entrées | précision |
|---|---|---|---|---|---|
| `hh_id` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:591 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:a07b, ESPS.individus:a08 |  |
| `pers_id` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:592 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:numpers |  |
| `pond_i` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:425 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:poids3_a |  |
| `cov_m_region` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:710 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:reg |  |
| `cov_m_taille` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:432 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `cov_m_urbain_rural` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:705 | `openfisca_senegal.data.revenus:donnees_menage` | ESPS.menages:milieu |  |
| `cov_m_conso` | arrondi | 03-prepare-data-sen/3b-gen-inc-data.do:623 | `openfisca_senegal.data.revenus:construire_revenus` |  | tolérance relative 2e-07; somme des dépenses non durables du fichier de consommation |
| `cov_m_conso_inclu_equipement` | arrondi | 03-prepare-data-sen/3b-gen-inc-data.do:625 | `openfisca_senegal.data.revenus:construire_revenus` |  | tolérance relative 2e-07 |
| `cov_i_age` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:679 | `openfisca_senegal.data.revenus:lire_individus` | ESPS.individus:b3 |  |
| `cov_i_sexe` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:693 | `openfisca_senegal.data.revenus:covariables_individu` | ESPS.individus:b2 |  |
| `cov_i_lien_cm` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:413 | `openfisca_senegal.data.revenus:covariables_individu` | ESPS.individus:b1 |  |
| `cov_i_statut_matrimonial` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:533 | `openfisca_senegal.data.revenus:covariables_individu` | ESPS.individus:b4 |  |
| `cov_i_classe_frequente` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:566 | `openfisca_senegal.data.revenus:covariables_individu` | ESPS.individus:c9 |  |
| `cov_i_type_ecole` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:579 | `openfisca_senegal.data.revenus:covariables_individu` | ESPS.individus:c10 |  |
| `cov_i_cadre` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:701 | `openfisca_senegal.data.revenus:covariables_individu` | ESPS.individus:e12 |  |
| `cov_i_no_pere` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:42 | `openfisca_senegal.data.revenus:numeros_des_parents` | ESPS.individus:b9, ESPS.individus:b10 |  |
| `cov_i_no_mere` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:58 | `openfisca_senegal.data.revenus:numeros_des_parents` | ESPS.individus:b11, ESPS.individus:b12 |  |
| `cov_i_secteur_publique_prive` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:138 | `openfisca_senegal.data.revenus:secteurs` | ESPS.individus:e12, ESPS.individus:e10, ESPS.individus:e13_1, ESPS.individus:e18a, ESPS.individus:e19, ESPS.individus:e20 |  |
| `cov_i_secteur_formel_informel` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:147 | `openfisca_senegal.data.revenus:secteurs` | ESPS.individus:e13_1 |  |
| `cov_i_secteur_calage` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:184 | `openfisca_senegal.data.revenus:secteurs` | ESPS.individus:e20 |  |
| `cov_i_secteur_activite` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:469 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `cov_i_categorie_CGU` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:477 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:e24i |  |
| `cov_i_taxe_Ntaxe` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:697 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `rev_i_salaires_formels` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:436 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `rev_i_salaires_informels` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:250 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `rev_i_independants_taxe` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:495 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:e24i |  |
| `rev_i_independants_Ntaxe` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:499 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `rev_i_agricoles` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:244 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `rev_i_locatifs` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:211 | `openfisca_senegal.data.revenus:revenus_hors_emploi` | ESPS.individus:fr1, ESPS.individus:fr2a |  |
| `rev_i_pensions` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:207 | `openfisca_senegal.data.revenus:revenus_hors_emploi` | ESPS.individus:fr1, ESPS.individus:fr2a |  |
| `rev_i_autres_revenus_capital` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:668 | `openfisca_senegal.data.revenus:construire_revenus` |  |  |
| `rev_i_autres` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:670 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:e14b, ESPS.individus:d5 |  |
| `rev_i_autres_transferts` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:672 | `openfisca_senegal.data.revenus:transferts_recus` | ESPS.individus:ftr2, ESPS.individus:ftr7, ESPS.individus:ftr8 |  |
| `rev_i_transferts_publics` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:674 | `openfisca_senegal.data.revenus:construire_revenus` | ESPS.individus:c12 |  |
| `rev_i_autoconsommation` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:519 | `openfisca_senegal.data.revenus:donnees_menage` | ESPS.menages:I8_ |  |
| `rev_i_loyers_imputes` | verifiee | 03-prepare-data-sen/3b-gen-inc-data.do:666 | `openfisca_senegal.data.revenus:construire_revenus` |  | loyer imputé : produit 143 du fichier de consommation, réparti par tête |

## TaxeIneq_prdt_SEN.dta

verifiee : 4, arrondi : 1.

| colonne | statut | script source | étape | entrées | précision |
|---|---|---|---|---|---|
| `hh_id` | verifiee | 03-prepare-data-sen/3a-gen-cons-data.do:90 | `openfisca_senegal.data.consommation:depenses_brutes` |  |  |
| `prod_id` | verifiee | 03-prepare-data-sen/3a-gen-cons-data.do:88 | `openfisca_senegal.data.consommation:depenses_brutes` |  |  |
| `depense` | arrondi | 03-prepare-data-sen/3a-gen-cons-data.do:85 | `openfisca_senegal.data.consommation:depenses_brutes` |  | tolérance relative 2e-07; 409 lignes sur 281 395 au bruit de la simple précision (<= 0,0625 FCFA) |
| `label` | verifiee | 03-prepare-data-sen/3a-gen-cons-data.do:94 | `openfisca_senegal.data.consommation:construire_consommation` |  |  |
| `durable` | verifiee | 03-prepare-data-sen/3a-gen-cons-data.do:690 | `openfisca_senegal.data.consommation:construire_consommation` |  |  |
