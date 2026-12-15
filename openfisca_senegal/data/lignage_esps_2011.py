"""Lignage des fichiers TaxIneq produits à partir de l'ESPS 2011 : une déclaration par colonne.

Les fichiers préparent l'ESPS 2011 pour être injectée dans openfisca-ceq-afrique-ouest. Pour chaque colonne : l'étape
qui la calcule, les variables brutes lues (``ESPS.individus`` = ``Individus_echantillon_réduit.dta``,
``ESPS.menages`` = ``Ménage_Complet_echantillon_réduit.dta``, variables nommées ``menage_<variable>`` dans le graphe,
``menage_P2`` et ``menage_I8`` pour les groupes P2_* et I8_*, ``ESPS.equipements`` = fichier des équipements), les variables du modèle qu'elle alimente (table de
correspondance ``data_ceq_correspondence`` d'openfisca-ceq-afrique-ouest ; les dépenses passent par les postes
COICOP), la trace du do-file TaxIneq de départ (racine : dossier ``do`` du projet TaxIneq) et son statut de
vérification contre les fichiers Stata livrés. Le test de reproduction compare chaque colonne selon ce statut ; un statut faux fait échouer
le test. Rendu : ``python -m openfisca_senegal.data lignage``.

Les montants de revenus et ``cov_m_conso`` passent ensuite par la correction des valeurs aberrantes
(``3b-gen-inc-data.do``, l. 733), les dépenses par celle de leur poste (``3a-gen-cons-data.do``, l. 282-652).
"""

from openfisca_senegal.data._lignage import Colonne, Lignage
from openfisca_senegal.data.consommation import GRAPHE as GRAPHE_CONSOMMATION
from openfisca_senegal.data.revenus import GRAPHE

REVENUS = "TaxeIneq_inc_harm_SEN.dta"
CONSOMMATION = "TaxeIneq_prdt_SEN.dta"
INC = "03-prepare-data-sen/3b-gen-inc-data.do"
CONS = "03-prepare-data-sen/3a-gen-cons-data.do"
ARRONDI = 2e-7  # simple précision de Stata
R = "openfisca_senegal.data.revenus"
C = "openfisca_senegal.data.consommation"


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


def _source(entree):
    """Nom d'entrée du graphe des revenus -> ``SOURCE:variable``."""
    tables = {
        "menages": "ESPS.menages:menages",
        "equipements": "ESPS.equipements:equipements",
        "consommation": f"{CONSOMMATION}:consommation",
    }
    if entree in tables:
        return tables[entree]
    if entree.startswith("menage_"):
        return f"ESPS.menages:{entree}"
    return f"ESPS.individus:{entree}"


def revenu(nom, ligne, motif, statut="verifiee", **autres):
    """Colonne des revenus : son étape est le nœud du même nom du graphe des revenus, ses entrées brutes sa tranche
    amont (dérivées du code, pas déclarées)."""
    return Colonne(
        REVENUS,
        nom,
        f"{R}:{nom}",
        statut,
        reference=f"{INC}:{ligne}",
        motif=motif,
        entrees=tuple(_source(e) for e in GRAPHE.entrees_de(nom)),
        cibles=_cibles(nom),
        **autres,
    )


def consommation(nom, ligne, motif, statut="verifiee", **autres):
    """Colonne de la consommation (table ménage × produit) : son étape est le nœud final ``consommation`` du graphe de
    la consommation, ses entrées brutes la tranche amont de ce nœud (dérivées du code). Le détail par table
    intermédiaire : ``python -m openfisca_senegal.data fiche --consommation <table>``."""
    return Colonne(
        CONSOMMATION,
        nom,
        f"{C}:consommation",
        statut,
        reference=f"{CONS}:{ligne}",
        motif=motif,
        entrees=tuple(_source(e) for e in GRAPHE_CONSOMMATION.entrees_de("consommation")),
        **autres,
    )


LIGNAGE = Lignage(
    [
        # --- identifiants, poids, ménage ---
        revenu("hh_id", 591, 'gen hh_id=string(a07b)+"0"+string(a08)'),
        revenu("pers_id", 592, "gen pers_id="),
        revenu("pond_i", 425, "gen weight_pc=poids3_a"),
        revenu("cov_m_region", 710, "rename reg"),
        revenu("cov_m_taille", 432, "egen hhsize=total(hh_member)"),
        revenu("cov_m_urbain_rural", 705, "rename milieu"),
        revenu(
            "cov_m_conso",
            623,
            "rename depense0 cov_m_conso",
            statut="arrondi",
            tolerance=ARRONDI,
            note="somme des dépenses non durables du fichier de consommation",
        ),
        revenu(
            "cov_m_conso_inclu_equipement",
            625,
            "egen cov_m_conso_inclu_equipement",
            statut="arrondi",
            tolerance=ARRONDI,
        ),
        # --- covariables individuelles ---
        revenu("cov_i_age", 679, "rename age"),
        revenu("cov_i_sexe", 693, 'sex (1 = 1 "homme")'),
        revenu("cov_i_lien_cm", 413, "gen link_to_head=1 if b1==1"),
        revenu("cov_i_statut_matrimonial", 533, "gen mstatus_ind=1 if b4<=5"),
        revenu("cov_i_classe_frequente", 566, "gen educ_harm=1"),
        revenu("cov_i_type_ecole", 579, "recode c10"),
        revenu("cov_i_cadre", 701, 'e12 (1 2=2 "cadre")'),
        revenu("cov_i_no_pere", 42, "gen cov_i_no_pere=num_pere"),
        revenu("cov_i_no_mere", 58, "gen cov_i_no_mere=num_mere"),
        # --- secteurs ---
        revenu(
            "cov_i_secteur_publique_prive",
            138,
            "sal_pub = 1 if CSP==1",
        ),
        revenu("cov_i_secteur_formel_informel", 147, "gen formel_2=1 if sal_pub!=."),
        revenu("cov_i_secteur_calage", 184, "gen cov_i_secteur_calage = 1 if sect == 1"),
        revenu("cov_i_secteur_activite", 469, "gen sector_ind=1 if sect==1"),
        revenu("cov_i_categorie_CGU", 477, "gen cov_i_categorie_CGU=1"),
        revenu("cov_i_taxe_Ntaxe", 697, "cov_i_taxe_Ntaxe=1 if cont_imp_upi==1"),
        # --- revenus ---
        revenu(
            "rev_i_salaires_formels",
            436,
            "egen wage_formal_ind=rowtotal(rev_sal_pri rev_sal_pub)",
        ),
        revenu("rev_i_salaires_informels", 250, "gen rev_sal_inf = e11a_annuel if sect==3"),
        revenu(
            "rev_i_independants_taxe",
            495,
            "gen rev_indep_taxe=non_agric_inc_ind",
        ),
        revenu("rev_i_independants_Ntaxe", 499, "gen rev_indep_nontaxe=non_agric_inc_ind"),
        revenu("rev_i_agricoles", 244, "gen rev_agr = e11a_annuel if sect==1"),
        revenu("rev_i_locatifs", 211, "gen rev_fon = fr2a if fr1==4"),
        revenu("rev_i_pensions", 207, "gen rev_retraite = fr2a if fr1==2"),
        revenu("rev_i_autres_revenus_capital", 668, "egen rev_i_autres_revenus_capital"),
        revenu("rev_i_autres", 670, "egen rev_i_autres"),
        revenu(
            "rev_i_autres_transferts",
            672,
            "egen rev_i_autres_transferts",
        ),
        revenu("rev_i_transferts_publics", 674, "egen rev_i_transferts_publics"),
        revenu("rev_i_autoconsommation", 519, "egen inc_autoCons_hh=rowtotal(I8_*)"),
        revenu(
            "rev_i_loyers_imputes",
            666,
            "gen  rev_i_loyers_imputes",
            note="loyer imputé : produit 143 du fichier de consommation, réparti par tête",
        ),
        # --- consommation ---
        consommation("hh_id", 90, 'gen hh_id=string(a07b)+"0"+string(a08)'),
        consommation("prod_id", 88, "gen prod_id=indice+equipement*1000"),
        consommation(
            "depense",
            85,
            "gen depense=depprod_ if equipement==0",
            statut="arrondi",
            tolerance=ARRONDI,
            note="409 lignes sur 281 395 au bruit de la simple précision (<= 0,0625 FCFA)",
        ),
        consommation("label", 94, "keepusing(label)"),
        consommation("durable", 690, 'gen durable = post == "Equipement"'),
    ]
)
