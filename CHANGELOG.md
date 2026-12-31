# Changelog

## 0.30.0

Contribution globale foncière (CGF) réintroduite, sourcée (#161 ; openfisca/openfisca-ceq-afrique-ouest#3, point 1) :
`contribution_globale_fonciere` (individu, annuelle), ajoutée à l'impôt du ménage `impot_revenu` (lu par l'étude CEQ
comme `personal_income_tax`) ; `impot_revenus` (individu) reste l'impôt sur le revenu proprement dit.
Paramètres `prelevements_obligatoires.impots_directs.cgf` (`bareme`, `montant_minimum`, `plafond`) :
- revenus 2013 (CGI 2012, loi n° 2012-31, art. 75 et 78, J.O. n° 6706 du 31-12-2012, p. 1466-1467 ; art. 718) : taux
  de la catégorie appliqué à **tout** le revenu foncier brut (8 %, 10 %, 12 %, 14 % ; seuils 1,8, 2,1 et 2,4 M F),
  minimum 50 000 F, plafond 3 M F ;
- dès le 1er janvier 2018 (loi n° 2018-10, art. 58 et 61, J.O. n° 7082 du 30-03-2018, p. 349-350 et 359) : 1, 1,5
  ou 2 mois de loyer (seuils 12 et 18 M F), minimum 30 000 F, plafond 30 M F.
La formule de la branche `ceq` appliquait le barème comme un barème marginal multiplié une seconde fois par le
revenu ; elle est corrigée (barème `single_amount`). Hypothèses et limites : tous les éligibles relèvent de la CGF
(option de 2018, sortie de l'art. 77 non modélisées) ; au-delà du plafond, le régime du revenu net foncier
(art. 66 à 68) n'est pas modélisé (impôt nul). CFCE non réintroduite (aucune étude ne la lit).

## 0.29.30

`droits_accises.yaml` : trois références de la loi n° 2009-19 (tabacs, alcools, boissons gazeuses) mises entre
guillemets ; le « : » en faisait une table YAML qui faisait échouer l'explorateur (OUT-11). Aucun calcul changé.

## 0.29.29

Droits d'accises avant le CGI 2012 (`prelevements_obligatoires.impots_indirects.droits_accises`) : valeurs de la
loi n° 2009-19 du 9 mars 2009 (article unique, art. 333 et 368 de l'ancien CGI ; J.O. n° 6480 du 18 juillet 2009),
en vigueur au 22 juillet 2009 (loi n° 70-14, art. 2) : `tabacs` 45 % (premiums et autres tabacs ; 20 % pour les
cigarettes économiques, non retenu), `alcools` 40 %, `autres_boissons` 2,75 % (boissons gazeuses seulement).
Sert la chaîne CEQ sur l'ESPS 2011 (openfisca-ceq-afrique-ouest#61, Q220). Contrôle négatif des lois de
finances 2010 à 2012 non fait. Café et thé, corps gras, parfums (12,5 % sous l'art. 333) et taxe additionnelle
par litre (seuils de 18° et non de 15°) non saisis.

## 0.29.28

IPRES, plafonds mensuels (`prelevements_obligatoires.prelevements_sociaux.ipres.regime_general.plafond_mensuel` et
`regime_cadres.plafond_mensuel`) : départ au 1976-01-01 au lieu du 1950-01-01 conventionnel. Le décret n° 75-455 (affiliation
obligatoire à un régime de retraite) entre en vigueur le 1er janvier 1976 selon son art. 21 remplacé par le décret
n° 76-017 du 9 janvier 1976 (J.O. n° 4480 du 20-03-1976, p. 422-423 ; « 1975 » était une erreur de frappe). Valeurs
inchangées ; aucun calcul changé après 1976 (les taux IPRES partent de 1994).

## 0.29.27

`categorie_cgu` : docstring et libellé alignés sur la convention Q217 a (openfisca-ceq-afrique-ouest#63). La
catégorie CGU est une entrée lue dans l'enquête ; aucune règle d'éligibilité n'est codée ; -1 = hors CGU. Aucun
changement de calcul.

## 0.29.26

Cotisation maladie (`prelevements_obligatoires.prelevements_sociaux.maladie`) : les trois feuilles (plafond mensuel
de 60 000 F, taux minimaux de 2 % employeur et 2 % salarié) partent du 1975-08-14, date du décret n° 75-895 (J.O.
n° 4447) qui rend les IPM obligatoires, au lieu du 1950-01-01 conventionnel. Valeurs inchangées ; elles sont fixées
par un arrêté conjoint non lu (note mise à jour). Les cotisations maladie ne sont plus définies avant cette date.

## 0.29.25

Cotisation maladie (`prelevements_obligatoires.prelevements_sociaux.maladie`) : références et notes mises à jour après
lecture au J.O. du décret n° 75-895 (J.O. n° 4447, p. 1360-1365 : taux et plafond renvoyés à un arrêté conjoint,
art. 28) et de l'arrêté interministériel n° 2159 du 18 février 2013 (J.O. n° 6742, p. 679-680, art. 5 : 15 % au
plus, 4 à 15 % la première année, plafond de 250 000 F). Arrêtés de 1976 non trouvés aux sommaires des J.O. d'août
1976 à décembre 1977. Aucune valeur ni date ne change.

## 0.29.24

Référence de `marche_travail.duree_mensuelle_reference` datée au 1996-01-01 : décret n° 96-154 du 19 février 1996
(SMIG fixé pour les professions au régime de 40 heures hebdomadaires, art. 1er ; effet au 1er janvier 1996, art. 6 ;
J.O. n° 5676, p. 99-100), à la place de la loi n° 97-17 (Code du travail de décembre 1997), postérieure à la date
d'effet et désormais citée en note. Aucune valeur ni formule ne change.

## 0.29.23

Paramètres de prestations sans formule (décision Q165 b des repères socio-fiscaux du Sénégal), vérifiés sur le texte
du J.O. : régime complémentaire des fonctionnaires (`prestations_sociales.fnr.regime_complementaire` : valeur du point
162,16 F, coût du point 16 750 F, 130 points gratuits par an au 1er juillet 2018 ; arrêté n° 024334, J.O. n° 7372,
p. 1949) ; revalorisation de 10 % des rentes d'accidents du travail au 1er janvier 2023
(`prestations_sociales.css.rentes_at.coefficient_revalorisation` ; arrêté n° 024319, J.O. n° 7665, p. 1185). Aucune
formule ne les lit encore. Montants non trouvés au J.O. 2020-2026 : `docs/notes/backlog-prestations.md`.

## 0.29.22

Test par année aligné sur le gabarit du socle (`tests/test_years.py`, ex-`test_annees.py` ; règle commune des
modèles, MOD-23) : `OUTSIDE_MODEL` (impôts indirects = cadre CEQ, revenus = entrées de l'injecteur), modes et
variantes cadre / non-cadre nommés, chaque entrée à sa période ; années 2019 et 2022 ajoutées (seconde année des
EHCVM). Aucun paramètre ni aucune formule ne change.

Plafonds IPRES (régime général et cadres) : valeurs inchangées (300 000 / 900 000 F au 2016-04-01, 360 000 /
1 080 000 F au 2017-01-01, décision de l'auteur des repères, Q161 a) ; références de 2017 ajoutées (annonces de
l'IPRES et de la presse, niveau « annoncé ») et contradiction avec le J.O. n° 7279 exposée dans le ticket #156,
qui demande une source officielle.

## 0.29.21

Références datées, suite (`ppg-explorer audit`, palier C) : 32 références indexées par la date d'effet de la valeur
que le texte fixe, d'après les textes déjà établis dans les repères socio-fiscaux du Sénégal (métadonnées seules,
aucune valeur ni date de valeur ne change) : SMIG horaire (décrets 96-154, 2019-103, 2023-1710), nombre de parts
(4 paramètres), abattement et minimum de retraite, barème progressif (2013, 2022), seuil d'imposabilité de
l'ancien droit proportionnel, taux de la CGU (2013, 2020), droits d'accises (10), droits d'enregistrement (8),
plafonds IPRES (2). Deux descriptions de nœud ajoutées (`abattement_proportionnel`, `droits_douane`).
Laissés non datés : dates de valeur conventionnelles ou textes non lus.

## 0.29.20

Références datées (`ppg-explorer fix --tier B`, socle public-policy-guides/core) : 79 références non datées de
paramètres à une seule date de valeur sont indexées par cette date (métadonnées seules, aucune valeur ne change).
Sondage contre les textes et les notes : 79 justes, 4 exclus (durée mensuelle de référence au 1996-01-01, date
conventionnelle ; taux réduit de TVA au 2011-01-01, date tirée d'un exposé des motifs de 2015 ; taux minimum et
maximum AT/MP au 1973-08-04, date de publication du Code de la sécurité sociale).

## 0.29.19

Barèmes de l'IR (`bareme_impot_progressif`, `bareme_impot_progressif_par_part`) : le texte long de
`metadata.description` est fusionné en tête de `metadata.documentation`. Depuis 0.29.15 (libellé court à la racine),
les deux champs `description` différaient, ce que refuse la conversion de l'explorateur des paramètres
(legislation-parameters-explorer : « Field is present both in parameter and its metadata, with different values ») ;
la construction de parameters.sn.tax-benefit.org échouait. Aucune valeur ne change.

## 0.29.18

Inversion de la pension nette en pension brute (`pension_retraite_brut`, `inversion.py`), à partir du 2013-01-01
(CGI 2012) : droit progressif de l'art. 173 sur la pension diminuée de l'abattement de 40 % avec un minimum de
1 800 000 F (art. 164.1), inversé exactement par un barème marginal équivalent (`bareme_impot_pension_2013`).
La formule rendait 0 pour toute année ≥ 2013 : pensions CEQ nulles sur l'EHCVM 2021 (openfisca-ceq-afrique-ouest,
OUT-06). **Résultats changés à partir de 2013 en mode inversion** ; avant 2013 et en calcul direct, inchangés.
Test d'aller-retour net → brut → net (2014, 2021, 2024).

## 0.29.17

Test `tests/test_annees.py` : toutes les variables à formule calculent pour 2011, 2014, 2018, 2021, 2023 et 2025,
en mode inversion (défaut) et en calcul direct, cadres et non-cadres. Il a révélé et l'on corrige :
- `reduction_impots_pour_charge_famille` : formule à partir du 2013-01-01 seulement (paramètres du CGI 2012) ;
  avant 2013 elle levait `ParameterNotFoundError` (la réduction n'entrait pas dans l'impôt, résultat inchangé) ;
- calcul direct (`inversion=False`) : `pension_retraite_brut`, `revenu_non_salarie_brut`, `revenu_foncier_brut` et
  `autres_revenus_du_capital_brut` déclarés comme entrées (ils n'existaient que dans l'inversion) ; le mode inversion
  est inchangé.
`impots_indirects` (lit `tva`, fournie par openfisca-ceq-afrique-ouest) reste hors du test.

## 0.29.16

Inversion du salaire net en salaire brut (`salaire_brut`, `inversion.py`) :
- formule à partir du 2013-01-01 (CGI 2012) : droit progressif de l'art. 173 sur le salaire imposable diminué de
  l'abattement de 30 % plafonné à 900 000 F (art. 168 b), inversé exactement par un barème marginal équivalent
  (`bareme_impot_salaire_2013`). L'ancienne formule lisait `abattement_forfaitaire` (sans valeur depuis 2013) et
  levait `ParameterNotFoundError` pour toute année ≥ 2013 (EHCVM 2021) ;
- cadres, toutes années : la branche cadre appliquait le barème des cotisations (`calc`) au lieu de son inverse
  (`inverse().calc`) et rendait les seules cotisations (210 040 F de brut pour 2 000 000 F de net en 2012).
  **Résultats changés pour les cadres avant 2013** (ESPS 2011) ; inchangés pour les non-cadres avant 2013.
Test d'aller-retour net → brut → net (2011, 2014, 2021, 2024, cadres et non-cadres).

## 0.29.15

Libellés : `bareme_impot_progressif` et `bareme_impot_progressif_par_part` reçoivent une `description` à la racine
(elle n'était que dans `metadata`, que les interfaces ne lisent pas : le lab affichait le nom brut du paramètre).
Aucune valeur changée.

## 0.29.14

`revenu_foncier_brut` : formule à partir du 2013-01-01 qui renvoie le revenu locatif tel quel. Le CGI 2012 (loi
n° 2012-31) supprime le droit proportionnel de 20 % sur les revenus fonciers (paramètre `revenus_fonciers` nul au
2013-01-01) ; l'ancienne inversion divisait par ce paramètre et levait `ParameterNotFoundError` pour toute année
≥ 2013, même sans revenu locatif (cadre CEQ, cas types 2023, EHCVM 2018/2021). Résultats inchangés avant 2013.

## 0.29.13

Paramètres CSS : valeurs du 2013-01-01 retirées (doublons sans texte, même valeur que la précédente) ;
`accidents_travail.taux_maximum` (5 %) daté du 1973-08-04 (loi n° 73-37, art. 143, J.O. n° 4308 du 04-08-1973),
comme `taux_minimum`. Résultats inchangés à partir de 2013 ; taux maximal AT/MP désormais défini avant 2013.

## 0.29.12

`marche_travail.smig_horaire` : 370,526 F l'heure au 2023-07-01 (décret n° 2023-1710 du 7 août 2023, art. 1er et 6,
J.O. n° 7653 du 19-08-2023, p. 1026-1027) ; date du 1996-01-01 vérifiée au J.O. (décret n° 96-154, art. 6, J.O.
n° 5676) ; références datées. Paramètre utilisé par aucune formule : résultats inchangés.

## 0.29.11

Dates d'effet ; résultats inchangés (les formules d'avant 2013 commencent en 2007). Ancien CGI, art. 111-I-2
(`bareme_impot_proportionnel.revenus_fonciers`, 20 %) et art. 99 c (`abattement_proportionnel.abattement_frais_professionnels`,
10 %) : rédaction d'origine de la loi n° 92-40 du 9 juillet 1992, attestée par la version consolidée annotée de la
DGID (2008, p. PDF 111 et 102), qui ne leur signale aucune loi modificative. Datés des revenus 1993 (date
conventionnelle, au plus tard : loi promulguée le 9 juillet 1992 ; J.O. n° 5476 non lu) au lieu du 2007-01-01. Fin du taux foncier au 2013-01-01 (CGI de 2012, sans
droit proportionnel).

## 0.29.10

Références seulement : la loi n° 2012-31 (CGI de 2012) est citée pour la fin des abattements de 10 % et 15 % de
l'ancien CGI au 2013-01-01 (`abattement_proportionnel.abattement_frais_professionnels` et `abattement_forfaitaire`).

## 0.29.9

Dates d'effet et références vérifiées au J.O. ; résultats inchangés (les formules d'avant 2013 commencent en 2007).
Ancien CGI, art. 111-3° (`bareme_impot_proportionnel.actions_interets`, `obligations`, `lots`,
`jetons_et_autres_remunerations`, `produits_des_comptes`) : 10, 13, 15, 16 et 8 % datés du 1997-01-01 (loi n° 97-11,
art. 3 et 4, J.O. n° 5742 du 10-05-1997 ; loi n° 97-19, art. 4 et 5, J.O. n° 5778 du 27-12-1997, p. 571) au lieu du
2007-01-01. Ancien CGI, art. 114 (`abattement_proportionnel.abattement_forfaitaire` 15 % et `abattement_salaire`
10 % avant les 13,2 % de 2005) : rédaction de la loi n° 95-06 du 5 janvier 1995 (J.O. n° 5619 du 04-02-1995,
p. 77-78), datée des revenus 1995 (au plus tard).

## 0.29.8

Références seulement : la loi n° 2012-31 (CGI de 2012) est citée pour la fin du droit proportionnel sur les
salaires au 2013-01-01 (`bareme_impot_proportionnel.seuil_imposabilite` et `salaires_imposables`).

## 0.29.7

Dates d'effet et références ; résultats inchangés (les formules d'avant 2013 commencent en 2007). Droit
proportionnel sur les salaires de l'ancien CGI (art. 111-I-1°, `bareme_impot_proportionnel.seuil_imposabilite` et
`salaires_imposables`) : 0 % jusqu'à 600 000 F et 11 % au-delà pour les revenus perçus à compter du 1er janvier
1999 (loi n° 98-52, art. 2 et 3, J.O. n° 5838 du 02-01-1999, p. 737-738), seuil porté à 700 000 F pour les revenus
perçus à compter du 1er janvier 2005 (loi n° 2004-39, art. 22, J.O. n° 6203 du 29-01-2005, p. 74). Les valeurs
commençaient au 2007-01-01 (branche ceq) sur la foi du CGI annoté de 2008 ; elles s'arrêtent désormais au
2013-01-01 (CGI de 2012, plus de droit proportionnel sur les salaires ; la variable s'arrêtait déjà en 2012).

## 0.29.6

Dates d'effet et références vérifiées au J.O. ; résultats inchangés à partir de 1997. L'abattement d'un tiers sur
les pensions et son minimum de 1 800 000 F (`abattement_proportionnel.abattement_retraite`,
`abattement_retraite_min`) commencent au 1996-01-01 au lieu du 1997-01-01 : loi n° 97-11 du 6 mai 1997, art. 3
(CGI de 1992, art. 96-I alinéa 2) et art. 4 (applicable aux pensions imposables à compter du 1er janvier 1996),
J.O. n° 5742 du 10-05-1997, p. 192 et 195. L'abattement de 13,2 % sur les salaires (`abattement_salaire`, 2005)
est confirmé : loi n° 2004-39 du 28 décembre 2004 (LF 2005), art. 22, applicable aux revenus perçus à compter du
1er janvier 2005, J.O. n° 6203 du 29-01-2005, p. 74. Le barème par part de 1999 (`bareme_impot_progressif_par_part`)
est vérifié sur le J.O. n° 5838 du 02-01-1999, p. 738 (loi n° 98-52, art. 2) ; sa date reste conventionnelle, la
clause d'effet (art. 3) ne nommant pas l'art. 112.

## 0.29.5

Dates d'effet et références ; résultats inchangés à partir de 2008. Les parts de quotient familial (plafond de 5,
demi-part par enfant, répartition entre les parents, demi-part du veuf avec enfant) commencent au 2008-01-01 au
lieu de la date 2007-01-01 de la branche ceq : loi n° 2008-01 du 8 janvier 2008, art. 2 (CGI de 1992, art. 105-II
et III) et art. 3 (applicable à compter du 1er janvier 2008), J.O. n° 6387 du 21-01-2008, p. 57-60. La rédaction
antérieure réservait au seul époux exerçant la puissance paternelle les parts dues aux enfants ; elle n'est pas
modélisée, et le nombre de parts n'est plus défini avant 2008.

## 0.29.4

Dates d'effet et références ; résultats inchangés à partir de 2007 sauf le prélèvement communautaire de solidarité
(PCS), qui n'entre dans aucune formule.

- Droits de douane : la redevance statistique (1 %) et le PCS (1 %) commencent au 2000-01-01 au lieu de la date
  bouche-trou 2007-01-01 (règlement n° 02/97/CM/UEMOA, art. 8 et 14 ; acte additionnel n° 07/99, art. 1er et 2) ;
  le PCS passe à 0,8 % au 2017-07-01 (acte additionnel n° 03/2017/CCEG/UEMOA, art. 1er ; maintenu par les actes
  n° 01/2018 et n° 01/2019). Références posées sur les feuilles.
- Impôt sur le revenu, ancien CGI : abattement d'un tiers sur les pensions et son minimum de 1 800 000 F datés des
  revenus 1997 (loi n° 97-11 du 6 mai 1997, art. 96-I) ; abattement de 13,2 % sur les salaires daté des revenus
  2005 (loi n° 2004-39 portant loi de finances pour 2005, art. 114), au lieu de la date 2007-01-01 de la branche ceq.
- Réduction de 15 % des artisans (CGI 2012, art. 172) : commence au 2013-01-01 ; le CGI de 1992 ne la connaît pas
  (son art. 111 réduit de moitié le taux du droit proportionnel). Le modèle ne l'utilisait qu'à partir de 2013.

## 0.29.3

Métadonnées seulement ; valeurs et résultats inchangés. Les montants forfaitaires de la contribution globale unique
(`cgu.montants.*`), qui prennent fin au 2013-01-01, citent aussi le texte qui y met fin : loi n° 2012-31 portant
CGI, art. 141 (barème proportionnel par tranches, J.O. n° 6706, p. 1478) et art. 720 (abrogation de la loi n° 92-40
instituant le CGI de 1992, p. 1603).

## 0.29.2

Métadonnées seulement ; valeurs et résultats inchangés. La référence légale (`metadata.reference`) des droits
d'enregistrement, des charges déductibles et du train de vie, posée jusqu'ici sur le nœud, est portée par chaque
paramètre feuille (33 paramètres), là où la lisent les outils qui comparent le modèle à la loi (accord guide ↔
modèle de public-policy-guides/senegal). Chaque feuille reçoit les seuls textes qui fixent ses valeurs : CGI 2012
(art. 471-472, 55 ou 169), loi n° 2015-06 pour les taux réécrits de l'art. 472, loi n° 2019-17 et CGI consolidé
DGID pour le droit fixe des sociétés, CGI consolidé DGID pour les bateaux à voiles.

## 0.29.1

Métadonnées seulement ; valeurs et résultats inchangés. Rend les paramètres lisibles par l'explorateur de
législation de LexImpact (openfisca-json-model), en vue de parameters.sn.tax-benefit.org.

* `units.yaml` : unités des paramètres (`/1`, `currency` en francs CFA, `hour`, et `year`, `month`, `day`).
* `index.yaml` : un titre pour chacun des 16 dossiers de paramètres.
* Les `statut` et `note` posés sur les valeurs (`values.<date>.metadata`) et sur les paramètres passent dans
  `metadata.notes`, au format de json-model : datés par la valeur qu'ils qualifient (`notes: {<date>: [{title,
  note}]}`), non datés quand ils portent sur tout le paramètre. Le titre reprend le statut :
  `date_conventionnelle` devient « Date d'effet conventionnelle (valeur établie, date non vérifiée) »,
  `conventionnel` « Valeur conventionnelle (non établie) ». Les notes identiques des tranches d'un barème sont
  fusionnées. Aucun texte n'est perdu.
* `droits_douane` : le `href` du nœud devient `reference` (deux adresses).

## 0.29.0

Ajout de valeurs ; résultats inchangés à partir de 2007.

* `cgu.montants` : tarif de 2004 de la contribution globale unique (loi n° 2004-12, art. 4 et 6, J.O. n° 6149 du
  23-02-2004 : art. 77 du CGI, applicable au 1er janvier 2004). Tarif de 2007 rattaché à sa source, la loi
  n° 2006-17 (art. 77 ter, J.O. n° 6291 du 05-08-2006), valeurs vérifiées ; date 2007-01-01 conservée
  (conventionnelle, documentée).

## 0.28.0

Ajout de paramètres ; résultats inchangés.

* `train_de_vie.bateaux_voiles` : bateaux de plaisance à voiles (CGI 2012, art. 169, J.O. n° 6706, p. 1484 ;
  correspondance tranches/montants d'après le CGI mis à jour par la DGID, janvier 2025).

## 0.27.0

Changement de structure de paramètres ; résultats inchangés hors droits d'enregistrement du 31-12-2012 au 03-01-2013.

* Nouveau paramètre `prelevements_obligatoires.impots_directs.bareme_impot_progressif_par_part` : barème du
  droit progressif appliqué par part (ancien CGI, art. 112, loi n° 98-52, lu dans le CGI annoté DGID 2008),
  daté des revenus 1999 (date conventionnelle, clause d'effet non lue), éteint au 2013-01-01.
* `bareme_impot_progressif` ne porte plus que le barème du CGI 2012 (art. 173) : branche 2007-01-01 et
  tranches 35 %-50 % retirées. Les formules d'avant 2013 (`droit_progressif*`, inversion `pension_retraite_brut`,
  `salaire_brut`) lisent le barème par part ; résultats identiques (test de non-régression revenus 2011).
* Droits d'enregistrement du CGI 2012 redatés du 2012-12-31 au 2013-01-04 (entrée en vigueur de droit commun,
  loi n° 70-14, art. 2, comme les droits d'accises) ; `official_journal_date` ajoutée.

## 0.26.0

Ajout de paramètres ; résultats inchangés.

* Nouveau nœud `prelevements_obligatoires.impots_directs.train_de_vie` : barème du revenu forfaitaire minimum
  d'après les éléments du train de vie (CGI 2012, art. 169, J.O. n° 6706, p. 1483-1484) : résidences, piscines,
  employés de maison, voitures, bateaux à moteur, chevaux de course, avions, frais de séjour à l'étranger.
  Bateaux à voiles et vergers non saisis. Paramètres seuls, sans variable.

## 0.25.0

Ajout de paramètres ; résultats inchangés.

* Nouveau nœud `prelevements_obligatoires.impots_directs.abattement_special_diplomatique` : abattement spécial
  de 10 % (20 % hors zone CFA) des agents de l'État en poste diplomatique ou consulaire (CGI 2012, art. 168 a,
  J.O. n° 6706, p. 1483), revenus 2013 et après. Paramètres seuls, sans variable.

## 0.24.0

Ajout de paramètres ; résultats inchangés.

* Nouveau nœud `prelevements_obligatoires.impots_directs.retenue_capitaux_mobiliers` : huit taux de retenue à la
  source sur les revenus de capitaux mobiliers (CGI 2012, art. 173-2, J.O. n° 6706, p. 1485 ; taux inchangés par la
  LFR 2022, art. 52, J.O. n° 7533, p. 599), revenus 2013 et après.
* Nouveau nœud `prelevements_obligatoires.impots_directs.charges_deductibles` : limites chiffrées des charges
  déductibles du revenu global (CGI 2012, art. 55, J.O. n° 6706, p. 1464) : pensions alimentaires, versements
  volontaires de retraite, assurance sur la vie, dons.
* `droits_enregistrement` : le droit fixe de 10 000 F (art. 471-II) cite désormais le J.O. de la loi de finances
  pour 2020 (loi n° 2019-17, art. 28, J.O. n° 7247 du 23-12-2019, p. 3300-3301).

Paramètres seuls, sans variable.

## 0.23.0

Évolution technique (incompatible pour qui lit les paramètres `reductions_pour_charge_de_famille.*`) et ajout de
paramètres ; résultats inchangés.

* Réduction d'impôt pour charge de famille (CGI 2012, art. 174.1) : les 27 feuilles à plat `taux_1` … `max_9`
  deviennent trois nœuds `taux`, `minimum` et `maximum`, chacun avec une feuille par nombre de parts
  (`parts_1`, `parts_1_5`, …, `parts_5`). Valeurs, dates et références inchangées ; formule de
  `reduction_impots_pour_charge_famille` simplifiée ; test YAML `reduction_charge_famille.yaml` (minimum,
  maximum, taux, une part).
* Nouveau nœud `prelevements_obligatoires.impots_indirects.droits_enregistrement` : sept droits proportionnels
  (art. 472) et deux droits fixes (art. 471), d'après le CGI de 2012, la loi n° 2015-06 et la loi de finances
  pour 2020 (CGI consolidé de la DGID). Paramètres seuls, sans variable.

## 0.22.0

Évolution technique (incompatible pour les utilisateurs des modules d'enquête).

* Le modèle ne charge plus de données d'enquête : retrait de `input_data_builder`, `survey_scenarios`, des tests
  d'enquête (`test_add_ceq_framework`, `test_survey_scenario_from_stata_data`,
  `test_survey_scenario_marginal_tax_rate`), du notebook `Fake-data-Senegal` et de l'extra `survey`
  (Survey-Manager retiré aussi de l'extra `notebook`).
* La préparation des données d'enquête (ESPS 2011, EHCVM 2021) vit dans
  [openfisca-ceq-afrique-ouest](https://github.com/openfisca/openfisca-ceq-afrique-ouest).
* Paramètre `coicop` de `CountryTaxBenefitSystem` sans effet (défaut `False`, avertissement de dépréciation si `True`) : le crochet importait un module retiré d'openfisca-ceq >= 3 et ne faisait plus rien ; les variables COICOP sont ajoutées par openfisca-ceq-afrique-ouest.

## 0.21.0

Changement des résultats pour les revenus de 2013 et après (avant 2013 : inchangés).

* Impôt sur le revenu (revenus de 2013 et après) : `impot_avant_reduction_famille` vaut `droit_progressif`, calculé
  sur `salaire_imposable` (salaire brut moins cotisations salariales) et `pension_retraite_brut`, avec les
  paramètres du CGI 2012 (art. 164.1, 168 b, 172). Jusqu'ici, la variable lisait les montants d'enquête `salaire`
  et `pension_retraite` avec des abattements écrits en dur (mêmes valeurs, mais abattement de pension non borné à
  la pension) ; l'impôt des situations décrites par leurs montants bruts (cas types) y était nul. Les tests YAML
  de 2016 saisissent désormais `salaire_imposable` (mêmes montants, mêmes résultats).
* `pension_retraite_brut` (inversion) : plus de fin de validité au 2012-12-31, qui annulait aussi une pension brute
  saisie à partir de 2013 ; la formule d'inversion rend 0 à partir de 2013.
* Tests : impôt de 2020 d'un cadre à 6 SMIG (vérifié à la main) et pension d'un retraité en 2020.

## 0.20.0

Ajouts, sans changement des résultats existants.

* SMIG : paramètres `marche_travail.smig_horaire` (209,10 F jusqu'au 31/05/2018, décret n° 96-154 ; 302,890 F au
  01/06/2018, 317,313 F au 01/01/2019 et 333,808 F au 01/12/2019, décret n° 2019-103 du 16/01/2019) et
  `marche_travail.duree_mensuelle_reference` (173,33 h = 40 h × 52 / 12). Date d'effet de 1996 conventionnelle
  (texte du décret n° 96-154 non lu).
* Cas types canoniques : module `openfisca_senegal.cas_types` (`canoniques.yaml`, `definitions()`,
  `situation(nom, annee, **modifications)`), salaires bruts et pension brute en multiples du SMIG, statut
  marital, enfants, qualité de cadre ; tests `tests/test_cas_types.py` (impôt de 2011 vérifié à la main).
* Limite documentée : à partir de 2013, `impot_revenus` lit `salaire` et `pension_retraite` (montants
  d'enquête) et non `salaire_imposable` ; l'impôt des cas types y est nul.

## 0.19.1

Publication PyPI par éditeur de confiance (OIDC) au lieu d'un jeton ; aucun changement du modèle.

## 0.19.0

Correction de droit de la CGU à partir de 2013 (change les résultats de 2013 et après ; 2011 inchangé).

* Barème marginal de 2013 à 2019 (CGI 2012, art. 141-I : « somme des montants résultant de la multiplication de
  la part du chiffre d'affaires contenue dans chacune des tranches … par le taux ») : les barèmes `taux` passent
  en `type: marginal_rate`. 0.18.0 appliquait le taux de la tranche atteinte à tout le chiffre d'affaires
  (prestataires, 2015 : 5 000 000 → 300 000 au lieu de 265 000). À partir de 2020, taux unique inchangé.
* Minimum de perception (art. 141-II, non modifié par la LF 2020) : 30 000 F pour les prestataires de services,
  25 000 F pour les commerçants et producteurs (et les revendeurs de ciment et de denrées), dès que le revenu
  non salarial brut est positif. Nouveau paramètre `cgu.minimum`.
* Inversion `revenu_non_salarie_brut` (2013 et après) : brut = max(net + minimum, inverse du barème marginal) ;
  un revenu net nul ou négatif est rendu tel quel. Calcul direct et inversion regroupés dans `openfisca_senegal/cgu.py`.
* Plafond de 50 000 000 F (art. 135) : au-delà, la CGU ne s'applique pas en droit (régime du réel, non modélisé) ;
  le modèle prolonge le dernier taux comme approximation, désormais documentée.
* Références : loi n° 2019-17 du 20-12-2019 (LF 2020) au J.O. n° 7247 du 23-12-2019, p. 3300 (art. 22 et 27) ;
  date d'effet 2020-01-01 déduite de l'année de la loi de finances. Taux de 4 % de la 1re tranche des
  prestataires vérifié sur l'image du J.O. n° 6706. La catégorie « ciment et denrées » disparaît par la
  réécriture de l'art. 141-I (art. 27), non par l'abrogation de l'art. 142.
* Tests : cas 2013+ recalculés (minimum, barème marginal), nouveaux cas 2015 et 2021.

## 0.18.0

Corrections de droit et d'implémentation (change les résultats, y compris pour 2011).

* CGU : les barèmes par tranche (montants avant 2013, taux à partir de 2013) sont déclarés `type: single_amount`.
  Sans ce type, OpenFisca les lisait comme des `MarginalAmountTaxScale` et **additionnait** les montants ou
  taux de toutes les tranches atteintes : en 2011, un chiffre d'affaires de 1 200 000 FCFA (autres
  producteurs et revendeurs) payait 110 000 au lieu de 60 000 (ancien CGI, art. 77 ter) ; en 2016, 20 000 000
  était taxé à 5 % au lieu de 3 %. Défaut hérité de la branche `ceq` (même comportement sous OpenFisca-Core 34).
  L'inversion `revenu_non_salarie_brut` suit le même barème.
* CGU : taux unique à partir de 2020 (loi n° 2019-17 du 20-12-2019, LF 2020, art. 141-I) : 5 % pour les
  prestataires de services, 2 % pour les commerçants et producteurs ; la catégorie des revendeurs de ciment
  et de denrées (art. 142, abrogé) passe au taux de 2 %. Source : CGI consolidé de la DGID (janvier 2025) ;
  J.O. de la loi non retrouvé ; date d'effet 2020-01-01 conventionnelle. Minimum de perception (art. 141-II)
  non modélisé.
* Droit progressif (2013 et après) : la réduction de 15 % des bénéfices (`abattement_benefice`) est
  rattachée au CGI 2012, art. 172 (artisans, ouvriers à façon, adhérents d'un centre de gestion agréé) et
  conditionnée par la nouvelle variable `eligible_reduction_artisan`, vraie par défaut (comportement inchangé
  tant qu'on ne la renseigne pas).

## 0.17.0

Première correction de droit sur les valeurs de 2011 reprises de `ceq` (change les résultats).

* Cotisation maladie : plafond mensuel de 60 000 FCFA jusqu'au 2013-02-18, puis 250 000 (arrêté
  interministériel n° 2159 du 18-02-2013, art. 5, non lu). La branche `ceq` appliquait 250 000 dès 2011. Source
  du 60 000 : rapport de présentation du décret n° 2012-832 (décret n° 75-895 non lu). Effet en 2011 : salaires
  mensuels entre 60 000 et 250 000 FCFA. Tests `droit_progressif.yaml`, `salaire_brut.yaml` et `cotisations_sociales.yaml` (2011, salaire moyen) recalculés.
* Retire les tests YAML de TVA (`tests/formulas/impots_indirects/tva.yaml` et son doublon
  `tests/ceq/formulas/test.yaml`) : les variables de dépenses par poste COICOP et de TVA sont créées par
  openfisca-ceq (`add_coicop_item_to_tax_benefit_system`), qui n'est pas une dépendance du paquet ; ces tests
  échouaient (« Simulation should be properly initialized »). Les deux cas (chaussures au taux normal,
  charbon de bois exonéré) sont à reprendre dans openfisca-ceq-afrique-ouest.

## 0.16.0

Intègre le modèle de la branche `ceq` (7c9b696, 2020), utilisé par l'application CEQ Afrique de l'Ouest
pour le Sénégal 2011, dans la ligne `master` (paramètres sourcés sur le J.O.). Les valeurs de 2011 de la
branche `ceq` sont reprises sans changement ; les corrections de droit viendront dans des versions séparées.

* **Renommage (changement incompatible)** : `est_marie`, `est_veuf`, `est_divorce` deviennent `marie`, `veuf`,
  `divorce` (noms de la branche `ceq` et d'openfisca-tunisia). `statut_marital` et son énumération
  `TypesStatutMarital` sont inchangés (même ordre que `TypesStatutMatrimonial` de `ceq`). Tests YAML, scripts
  et scénarios de `master` mis à jour.
* Ajoute les variables de `ceq` : cotisations sociales (`accidents_du_travail`, `famille`, `retraite_salarie`,
  `retraite_employeur`, `sante_salarie`, `sante_employeur`, `cotisations_salariales`, `cotisations_employeur`),
  `salaire_imposable`, `salaire_super_brut`, impôt sur le revenu d'avant 2013 (`droit_progressif`,
  `droit_proportionnel*`, `impot_revenu`, `salaire_net_a_payer`, `pension_net_a_payer`), CGU
  (`contribution_globale_unique`) et l'inversion des revenus nets en revenus bruts (`salaire_brut`,
  `pension_retraite_brut`, `revenu_non_salarie_brut`, `revenu_foncier_brut`, `autres_revenus_du_capital_brut`,
  module `inversion`). `CountryTaxBenefitSystem(coicop=True, inversion=True)`.
* `impot_revenus` : formule `ceq` (droit proportionnel + droit progressif) pour les revenus d'avant 2013
  (`formula_2007_01_01`) ; la formule de `master` est conservée, inchangée, à partir du 2013-01-01.
  `nombre_enfants` est calculé depuis le rôle « enfant » du ménage si aucune valeur n'est fournie.
* Cotisations : les formules lisent les paramètres `css/*` et `ipres/*` de `master` (taux et plafond mensuel),
  plus un nouveau groupe `maladie/*`.
* **Sources des valeurs reprises de `ceq`.** Les valeurs de 2011 sont confirmées par l'ancien CGI (CGI annoté
  2008, compilation DGID), le CGI 2012 (J.O. n° 6706), la loi n° 73-37 et des textes de l'IPRES ; chaque
  fichier cite sa source. Quand la valeur est établie mais pas sa date d'effet, `metadata.statut:
  date_conventionnelle` (la date reste celle de `ceq` — 1950, 2007 — ou une date non vérifiée, dite dans la note).
  Restent `statut: conventionnel` (valeur non établie) : `abattement_benefice` (15 %, introuvable dans l'ancien
  CGI) et le plafond `maladie` (250 000 FCFA établi depuis 2013 seulement ; 60 000 avant).
  Dates corrigées : taux IPRES au 1994-04-01, taux AT au 1973-08-04.
* **Plafonds IPRES** : 246 000 / 738 000 FCFA avant 2008, 256 000 / 768 000 au 2008-01-01 (valeurs de `ceq`,
  confirmées pour 2011), 300 000 / 900 000 au 2016-04-01, 360 000 / 1 080 000 au 2017-01-01 (non vérifié sur
  texte), 432 000 / 1 296 000 au 2022-06-01. Le J.O. n° 7279 du 07-03-2020 date à tort le plafond de 300 000
  du 1er janvier 2016 (note de service IPRES n° 006 du 15-01-2016). Seules les valeurs de 2016 à 2022 changent.
* Non modélisé : la réforme de la CGU de la loi n° 2019-17 (LF 2020 : taux uniques 5 % / 2 %, plancher), et le
  droit proportionnel sur les revenus de capitaux après 2013 (art. 173.2 du CGI 2012).
* `pension_retraite_brut` : fin au 2012-12-31 (l'inversion n'est valable que pour les revenus d'avant 2013 ;
  sur `ceq` elle échouait après 2013).
* Tests : tests YAML et `test_inversion` de `ceq` repris ; les valeurs attendues de la CGU 2016 sont corrigées
  (elles ignoraient l'inversion net → brut) et les assertions `impot_revenus` de 2016 ne sont pas reprises
  (la formule de `master` part de `salaire`, pas de `salaire_imposable`).
* Non repris de `ceq` : CFCE et CGF (variables et paramètres), `impots_directs` (ménage), `taxes_specifiques`
  (inutilisées), cotisations « taux maximal », notebooks et scripts.
* Note : le `CHANGELOG.md` de la 0.15.0 avait été vidé ; l'historique jusqu'à la 0.14.0 est rétabli (l'entrée
  0.15.0 — convention de date CGI 2012, clause d'effet art. 718 et délai de la loi 70-14 — n'y figure pas).

## 0.14.0

* Ajoute `metadata.official_journal_date` (format de baremes-ipp-yaml : `{<date de la valeur>: "AAAA-MM-JJ"}`, date de publication au J.O.) aux paramètres de `tva.taux_normal`, `droits_accises`, `impot_societes` et `contribution_fonciere` dont la référence donne le numéro du J.O. Non renseignée pour `tva.taux_reduit` (texte instituant non retrouvé) ni pour `droits_douane` (règlements UEMOA, hors J.O. du Sénégal).
* `impots_directs.impot_societes` (taux de l'IS, taux, minimum et maximum de l'IMF) : date de la valeur ramenée du 31 décembre 2012 au 1er janvier 2012. Le CGI de 2012 s'applique « aux résultats des exercices clos » au 31 décembre 2012 (loi n° 2012-31, art. 718) : l'impôt annuel se date du 1er janvier de l'exercice visé, 2012.
* `droits_accises` : documentation de datation complétée, dates inchangées. La loi de finances pour 2025 ne porte pas de clause d'effet (date du 15 janvier 2025 maintenue) ; la loi n° 2018-10 ne fixe de date d'effet qu'aux impôts directs (art. 61), le 4 avril 2018 reste à confirmer.

## 0.13.0 [#110](https://github.com/openfisca/openfisca-senegal/pull/110)

* Ajoute les références légales (CGI, loi n° 2012-31, art. 173-174) au barème de l'impôt,
  au quotient familial et aux réductions pour charge de famille (33 paramètres sourcés).
* Introduit les paramètres des cotisations sociales (`prelevements_obligatoires/prelevements_sociaux`) :
  IPRES (régime général et complémentaire cadres) et CSS (prestations familiales, AT/MP), sourcés sur textes sénégalais (Code de la sécurité sociale 2026-19 et 73-37, J.O. n° 7279, portail CSS-IPRES),
  sources et lacunes documentées dans les métadonnées.

## 0.12.0

* Ajoute des paramètres sourcés, repris des repères socio-fiscaux du Sénégal (valeurs d'après la loi) :
  - `impots_indirects.droits_accises` : 15 taxes spécifiques (tabacs, alcools, boissons, café, thé, corps gras, véhicules, cosmétiques, textiles, bouillons, produits pétroliers), CGI 2012 puis lois de 2018 à 2025, datées à leur entrée en vigueur (lois n° 70-14 et n° 2021-21 sur l'applicabilité des lois), non à leur signature ;
  - `impots_directs.impot_societes` : taux de l'IS et impôt minimum forfaitaire (CGI 2012) ;
  - `impots_directs.contribution_fonciere` : CFPB et CFPNB (CGI 2012, loi n° 2018-10).
* Paramètres seulement (aucune formule ne les utilise encore) ; références dans `metadata.reference`, réserves dans `documentation`.

### 0.11.4

* Datation de la TVA et des droits de douane (`prelevements_obligatoires.impots_indirects`), dates bouche-trou du 1er janvier 2007 remplacées :
  - `tva.taux_normal` (18 %) : 21 septembre 2001, entrée en vigueur de la loi n° 2001-07 publiée au J.O. n° 6007 du 18 septembre 2001 (loi n° 70-14, art. 2) ;
  - `tva.taux_reduit` (10 %) : 1er janvier 2011, exposé des motifs de la loi n° 2015-13 (texte instituant non retrouvé ; mois seul connu) ;
  - `droits_douane` : quatre premières catégories au 1er janvier 2000 (TEC UEMOA, règlement n° 02/97/CM/UEMOA), `biens_specifiques` (35 %) au 1er janvier 2015 (TEC CEDEAO, règlement n° 06/2014/CM/UEMOA).
* Références (`metadata.reference`) et notes de datation (`documentation`) ajoutées ; aucune valeur modifiée.
  Redevance statistique et PCS : dates inchangées (aucun texte n'en date le taux).

### 0.11.2 [#103](https://github.com/openfisca/openfisca-senegal/pull/103)

* Corrige la CI pour publier le paquet sur PyPi

### 0.11.1 [#100](https://github.com/openfisca/openfisca-senegal/pull/100)

* Corrige la CI pour publier le paquet sur PyPi

## 0.11.0 [#99](https://github.com/openfisca/openfisca-senegal/pull/99)

* Met à jour vers Python 3.11.
* Adaptation aux dernières versions d'Openfisca-Survey-Manager : modifications dans le survey-scenario
* Remplace la CircleCI par Github Action

## 0.10.3 [#86](https://github.com/openfisca/openfisca-senegal/pull/86)

* Fix CI and weights

### 0.9.2 [#58](https://github.com/openfisca/openfisca-senegal/pull/58)

* Mise à jour des dépendances notamment openfisca-ceq

### 0.9.1 [#52](https://github.com/openfisca/openfisca-senegal/pull/52)

* Amélioration technique
  - Utilise une notation cohérente pour `variation_factor`

## 0.9.0 [#51](https://github.com/openfisca/openfisca-senegal/pull/51)

* Amélioration technique
  - Permet de calculer le taux marginal d'imposition

## 0.8.0 [#39](https://github.com/openfisca/openfisca-senegal/pull/39)

* Amélioration technique
  - Construction des bases individus et ménages à partir des données brutes pour injection dans un SurveyScenario
  - Adapte à la dernière version de core (34.2.0) et survey-manager (0.20)
  - Ajoute variables de poids
  - Modifie les entités pour suivre celle de CEQ (comme Côte d'Ivoire et Mali)

## 0.7.6 [#37](https://github.com/openfisca/openfisca-senegal/pull/37)

* Évolution du système socio-fiscal.
* Zones impactées : `impots_directs`.
  - Ajoute: Nombre de parts pour veuf avec enfant

## 0.7.5 [#33](https://github.com/openfisca/openfisca-senegal/pull/33)

* Évolution du système socio-fiscal.
* Zones impactées : `impots_directs`.
  - Transformation des valeurs du code en paramètres de la législation

### 0.7.4 [#XX](https://github.com/openfisca/openfisca-senegal/pull/XX)

* Correction d'un crash
  - Rajoute scipy dans les dépendances

### 0.7.3 [#XX](https://github.com/openfisca/openfisca-senegal/pull/XX)

* Correction d'un crash
  - Corrige version de survey-manager dans les dépendances

### 0.7.2 [#XX](https://github.com/openfisca/openfisca-senegal/pull/XX)

* Correction d'un crash
  - Répare survey scenario

### 0.7.1 [#XX](https://github.com/openfisca/openfisca-senegal/pull/XX)

* Amélioration technique
  - Adapte à la dernière version de core et survey-manager (0.17.2)

## 0.7 [#12](https://github.com/openfisca/openfisca-senegal/pull/12)

* Amélioration technique
  - Adaptation du `SenegalSurveyScenario` pour coller à l'évolution d'OpenFisca-Survey-Manager

## 0.6

* Amélioration technique
  - Reoganisation du modèles pour coller à l'arborescence adoptée pour Mali et Côte d'Ivoire

### 0.5.6

* Correction de bug
* Détails : met à jour la dépendance à openfisca core et aux tests.

### 0.5.5

* Use core version up to 21.2

### 0.5.3

* Parameters no longer missing in package (fix MANIFEST.in)

### 0.5.2

* Migrate survey_scenario to core v20

### 0.5.1

* Add some links to execute notebooks on [mybinder](https://mybinder.org/)

## 0.5.0

* Migrate to core v20

### 0.4.3

* Migrate to core v14.1.2

### 0.4.2

* Use a core version that works with the api

### 0.4.1

* Fix OpenFisca-Survey-Manager dependency

## 0.4.0

* Add `SurveyScenario` class
* Add OpenFisca-Survey-Manager optional dependancy

### 0.3.1

* Clarify setup.cfg

## 0.3.0

* Add parameters.xml in MANIFEST.in

## 0.0.0

* Unreleased
