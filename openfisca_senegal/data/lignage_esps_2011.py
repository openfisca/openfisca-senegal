"""Lignage des fichiers TaxIneq produits à partir de l'ESPS 2011 : une déclaration par colonne.

Les fichiers préparent l'ESPS 2011 pour être injectée dans openfisca-ceq-afrique-ouest. Pour chaque colonne : l'étape
qui la calcule, les variables brutes lues (``ESPS.individus`` = ``Individus_echantillon_réduit.dta``,
``ESPS.menages`` = ``Ménage_Complet_echantillon_réduit.dta``), les variables du modèle qu'elle alimente (table de
correspondance ``data_ceq_correspondence`` d'openfisca-ceq-afrique-ouest ; les dépenses passent par les postes
COICOP), la trace du do-file TaxIneq de départ (racine : dossier ``do`` du projet TaxIneq) et son statut de
vérification contre les fichiers Stata livrés. Le test de reproduction compare chaque colonne selon ce statut ; un statut faux fait échouer
le test. Rendu : ``python -m openfisca_senegal.data lignage``.

Les montants de revenus et ``cov_m_conso`` passent ensuite par la correction des valeurs aberrantes
(``3b-gen-inc-data.do``, l. 733), les dépenses par celle de leur poste (``3a-gen-cons-data.do``, l. 282-652).
"""

from openfisca_senegal.data._lignage import Colonne, Lignage

REVENUS = "TaxeIneq_inc_harm_SEN.dta"
CONSOMMATION = "TaxeIneq_prdt_SEN.dta"
INC = "03-prepare-data-sen/3b-gen-inc-data.do"
CONS = "03-prepare-data-sen/3a-gen-cons-data.do"
ARRONDI = 2e-7  # simple précision de Stata
R = "openfisca_senegal.data.revenus"
C = "openfisca_senegal.data.consommation"


def _individus(*variables):
    return tuple(f"ESPS.individus:{v}" for v in variables)


def _menages(*variables):
    return tuple(f"ESPS.menages:{v}" for v in variables)


MODELE = "openfisca-ceq-afrique-ouest"
VARIABLES_DU_MODELE = {
    "hh_id": "household_id",
    "pers_id": "person_id",
    "pond_i": "person_weight",
    "cov_i_lien_cm": "household_role_index",
    "rev_i_autoconsommation": "autoconsumption",
    "rev_i_autres": "other_income",
    "rev_i_autres_transferts": "gifts_sales_durables",
    "rev_i_loyers_imputes": "imputed_rent",
    "rev_i_transferts_publics": "direct_transfers",
    "rev_i_agricoles": "revenu_agricole",
    "rev_i_autres_revenus_capital": "autres_revenus_du_capital",
    "rev_i_independants_Ntaxe": "revenu_informel_non_salarie",
    "rev_i_independants_taxe": "revenu_non_salarie",
    "rev_i_locatifs": "revenu_locatif",
    "rev_i_pensions": "pension_retraite",
    "rev_i_salaires_formels": "salaire",
    "rev_i_salaires_informels": "revenu_informel_salarie",
    "cov_i_categorie_CGU": "categorie_cgu",
    "cov_i_cadre": "cadre",
    "cov_i_classe_frequente": "eleve_enseignement_niveau",
    "cov_i_secteur_formel_informel": "secteur_formel",
    "cov_i_secteur_activite": "secteur_activite",
    "cov_i_secteur_calage": "secteur_calage",
    "cov_i_secteur_publique_prive": "secteur_public",
    "cov_i_statut_matrimonial": "statut_marital",
    "cov_i_type_ecole": "eleve_enseignement_public",
    "cov_m_urbain_rural": "urbain",
}
"""Colonne des revenus harmonisés -> variable d'openfisca-ceq-afrique-ouest (``data_ceq_correspondence``)."""


def _cibles(nom):
    return (f"{MODELE}:{VARIABLES_DU_MODELE[nom]}",) if nom in VARIABLES_DU_MODELE else ()


def revenu(nom, etape, ligne, motif, entrees=(), statut="verifiee", **autres):
    return Colonne(
        REVENUS,
        nom,
        f"{R}:{etape}",
        statut,
        reference=f"{INC}:{ligne}",
        motif=motif,
        entrees=entrees,
        cibles=_cibles(nom),
        **autres,
    )


def consommation(nom, etape, ligne, motif, entrees=(), statut="verifiee", **autres):
    return Colonne(
        CONSOMMATION, nom, f"{C}:{etape}", statut, reference=f"{CONS}:{ligne}", motif=motif, entrees=entrees, **autres
    )


LIGNAGE = Lignage(
    [
        # --- identifiants, poids, ménage ---
        revenu("hh_id", "construire_revenus", 591, 'gen hh_id=string(a07b)+"0"+string(a08)', _individus("a07b", "a08")),
        revenu("pers_id", "construire_revenus", 592, "gen pers_id=", _individus("numpers")),
        revenu("pond_i", "construire_revenus", 425, "gen weight_pc=poids3_a", _individus("poids3_a")),
        revenu("cov_m_region", "construire_revenus", 710, "rename reg", _individus("reg")),
        revenu("cov_m_taille", "construire_revenus", 432, "egen hhsize=total(hh_member)"),
        revenu("cov_m_urbain_rural", "donnees_menage", 705, "rename milieu", _menages("milieu")),
        revenu(
            "cov_m_conso",
            "construire_revenus",
            623,
            "rename depense0 cov_m_conso",
            statut="arrondi",
            tolerance=ARRONDI,
            note="somme des dépenses non durables du fichier de consommation",
        ),
        revenu(
            "cov_m_conso_inclu_equipement",
            "construire_revenus",
            625,
            "egen cov_m_conso_inclu_equipement",
            statut="arrondi",
            tolerance=ARRONDI,
        ),
        # --- covariables individuelles ---
        revenu("cov_i_age", "lire_individus", 679, "rename age", _individus("b3")),
        revenu("cov_i_sexe", "covariables_individu", 693, 'sex (1 = 1 "homme")', _individus("b2")),
        revenu("cov_i_lien_cm", "covariables_individu", 413, "gen link_to_head=1 if b1==1", _individus("b1")),
        revenu("cov_i_statut_matrimonial", "covariables_individu", 533, "gen mstatus_ind=1 if b4<=5", _individus("b4")),
        revenu("cov_i_classe_frequente", "covariables_individu", 566, "gen educ_harm=1", _individus("c9")),
        revenu("cov_i_type_ecole", "covariables_individu", 579, "recode c10", _individus("c10")),
        revenu("cov_i_cadre", "covariables_individu", 701, 'e12 (1 2=2 "cadre")', _individus("e12")),
        revenu("cov_i_no_pere", "numeros_des_parents", 42, "gen cov_i_no_pere=num_pere", _individus("b9", "b10")),
        revenu("cov_i_no_mere", "numeros_des_parents", 58, "gen cov_i_no_mere=num_mere", _individus("b11", "b12")),
        # --- secteurs ---
        revenu(
            "cov_i_secteur_publique_prive",
            "secteurs",
            138,
            "sal_pub = 1 if CSP==1",
            _individus("e12", "e10", "e13_1", "e18a", "e19", "e20"),
        ),
        revenu("cov_i_secteur_formel_informel", "secteurs", 147, "gen formel_2=1 if sal_pub!=.", _individus("e13_1")),
        revenu("cov_i_secteur_calage", "secteurs", 184, "gen cov_i_secteur_calage = 1 if sect == 1", _individus("e20")),
        revenu("cov_i_secteur_activite", "construire_revenus", 469, "gen sector_ind=1 if sect==1"),
        revenu("cov_i_categorie_CGU", "construire_revenus", 477, "gen cov_i_categorie_CGU=1", _individus("e24i")),
        revenu("cov_i_taxe_Ntaxe", "construire_revenus", 697, "cov_i_taxe_Ntaxe=1 if cont_imp_upi==1"),
        # --- revenus ---
        revenu(
            "rev_i_salaires_formels",
            "construire_revenus",
            436,
            "egen wage_formal_ind=rowtotal(rev_sal_pri rev_sal_pub)",
        ),
        revenu("rev_i_salaires_informels", "construire_revenus", 250, "gen rev_sal_inf = e11a_annuel if sect==3"),
        revenu(
            "rev_i_independants_taxe",
            "construire_revenus",
            495,
            "gen rev_indep_taxe=non_agric_inc_ind",
            _individus("e24i"),
        ),
        revenu("rev_i_independants_Ntaxe", "construire_revenus", 499, "gen rev_indep_nontaxe=non_agric_inc_ind"),
        revenu("rev_i_agricoles", "construire_revenus", 244, "gen rev_agr = e11a_annuel if sect==1"),
        revenu("rev_i_locatifs", "revenus_hors_emploi", 211, "gen rev_fon = fr2a if fr1==4", _individus("fr1", "fr2a")),
        revenu(
            "rev_i_pensions", "revenus_hors_emploi", 207, "gen rev_retraite = fr2a if fr1==2", _individus("fr1", "fr2a")
        ),
        revenu("rev_i_autres_revenus_capital", "construire_revenus", 668, "egen rev_i_autres_revenus_capital"),
        revenu("rev_i_autres", "construire_revenus", 670, "egen rev_i_autres", _individus("e14b", "d5")),
        revenu(
            "rev_i_autres_transferts",
            "transferts_recus",
            672,
            "egen rev_i_autres_transferts",
            _individus("ftr2", "ftr7", "ftr8"),
        ),
        revenu(
            "rev_i_transferts_publics", "construire_revenus", 674, "egen rev_i_transferts_publics", _individus("c12")
        ),
        revenu("rev_i_autoconsommation", "donnees_menage", 519, "egen inc_autoCons_hh=rowtotal(I8_*)", _menages("I8_")),
        revenu(
            "rev_i_loyers_imputes",
            "construire_revenus",
            666,
            "gen  rev_i_loyers_imputes",
            note="loyer imputé : produit 143 du fichier de consommation, réparti par tête",
        ),
        # --- consommation ---
        consommation("hh_id", "depenses_brutes", 90, 'gen hh_id=string(a07b)+"0"+string(a08)'),
        consommation("prod_id", "depenses_brutes", 88, "gen prod_id=indice+equipement*1000"),
        consommation(
            "depense",
            "depenses_brutes",
            85,
            "gen depense=depprod_ if equipement==0",
            statut="arrondi",
            tolerance=ARRONDI,
            note="409 lignes sur 281 395 au bruit de la simple précision (<= 0,0625 FCFA)",
        ),
        consommation("label", "construire_consommation", 94, "keepusing(label)"),
        consommation("durable", "construire_consommation", 690, 'gen durable = post == "Equipement"'),
    ]
)
