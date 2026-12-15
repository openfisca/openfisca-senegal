"""Revenus harmonisés et covariables par individu, ESPS 2011.

Réplique de ``03-prepare-data-sen/3b-gen-inc-data.do`` (projet TaxIneq, AFD, 2020), qui produit
``TaxeIneq_inc_harm_SEN.dta``. Entrées : les fichiers bruts de l'ESPS 2011 (ANSD) et la consommation produite par
:mod:`openfisca_senegal.data.consommation` (loyer imputé, consommation totale du ménage).

Les blocs commentés du do-file (détail des transferts versés, suppression des transferts intra-ménage, graphiques)
et les variables calculées mais non gardées (nombre d'enfants à charge, revenus BNC…) ne sont pas repris : ils n'ont
pas d'effet sur le fichier produit. Codes d'enquête : :mod:`openfisca_senegal.data.esps_2011`.
"""

import numpy as np
import pandas as pd

from openfisca_senegal.data._stata import chaine, corriger_aberrants, f32, le, lt, rowtotal
from openfisca_senegal.data.consommation import PRODUIT_LOYER_IMPUTE
from openfisca_senegal.data.esps_2011 import (
    BRANCHES_AGRICOLES,
    EXPEDITEUR_ETAT,
    EXPEDITEURS_ORGANISATIONS,
    EXPEDITEURS_PERSONNES,
    FICHIER_INDIVIDUS,
    FICHIER_MENAGES,
    PROFESSIONS_LIBERALES,
    Branche,
    Classe,
    Etablissement,
    LienParente,
    ModePaiement,
    Periodicite,
    Profession,
    ResidenceExpediteur,
    ResidenceParent,
    SituationMatrimoniale,
    TypeEntreprise,
)
from openfisca_senegal.data.esps_2011 import (
    CategorieSocioprofessionnelle as Csp,
)
from openfisca_senegal.data.esps_2011 import (
    SourceRevenuHorsEmploi as Source,
)

SEUIL_ABERRANTS = 4
AGE_ACTIF_MIN, AGE_ACTIF_MAX = 15, 98
REVENU_HORS_EMPLOI_PLAFOND = 1e7  # au-delà : remplacé par la moyenne

# Covariables : codes produits et leurs étiquettes (label define du do-file), écrites dans le .dta produit.
SECTEUR_PUBLIC, SECTEUR_PRIVE = 1, 2
FORMEL, INFORMEL = 1, 2
CALAGE_AGRICULTURE, CALAGE_INDUSTRIE, CALAGE_SERVICE = 1, 2, 3
ACTIF_AGRICOLE, SALARIE_FORMEL, SALARIE_INFORMEL, INDEPENDANT = 1, 2, 3, 4
CGU_COMMERCE_PRODUCTION_A, CGU_COMMERCE_PRODUCTION_B, CGU_SERVICES = 1, 2, 3
MARIE, CELIBATAIRE, VEUF_DIVORCE, NON_CONCERNE = 1, 2, 3, 4
MATERNELLE, PRIMAIRE, SECONDAIRE, SUPERIEUR = 1, 2, 3, 4
ECOLE_PUBLIQUE, ECOLE_PRIVEE = 1, 2
NON_CADRE, CADRE = 1, 2

ETIQUETTES = {
    "cov_i_secteur_publique_prive": {SECTEUR_PUBLIC: "public", SECTEUR_PRIVE: "prive"},
    "cov_i_secteur_formel_informel": {FORMEL: "formel", INFORMEL: "informel"},
    "cov_i_secteur_calage": {
        CALAGE_AGRICULTURE: "agriculture",
        CALAGE_INDUSTRIE: "industrie",
        CALAGE_SERVICE: "service",
    },
    "cov_i_lien_cm": {
        1: "Chef du menage",
        2: "Conjoint du CM",
        3: "Enfant du chef/conjoint du CM",
        4: "Pere/mere du CM/conjoint du CM",
        5: "Autre parent du CM/conjoint du CM",
        6: "Autres personnes non apparentees",
        7: "Domestique",
    },
    "cov_i_secteur_activite": {
        ACTIF_AGRICOLE: "Actif agricole",
        SALARIE_FORMEL: "Salarie/dependant formel",
        SALARIE_INFORMEL: "Salarie/dependant informel",
        INDEPENDANT: "Independant",
    },
    "cov_i_categorie_CGU": {
        CGU_COMMERCE_PRODUCTION_A: "CGU comm/prod A",
        CGU_COMMERCE_PRODUCTION_B: "CGU comm/prod B",
        CGU_SERVICES: "CGU service",
    },
    "cov_m_urbain_rural": {1: "urbain", 2: "rural"},
    "cov_i_statut_matrimonial": {
        MARIE: "Marie",
        CELIBATAIRE: "Celibataire",
        VEUF_DIVORCE: "Veuf, Divorce",
        NON_CONCERNE: "Non concerne",
    },
    "cov_i_classe_frequente": {
        MATERNELLE: "Maternelle",
        PRIMAIRE: "Primaire",
        SECONDAIRE: "Secondaire",
        SUPERIEUR: "Superieur",
    },
    "cov_i_type_ecole": {ECOLE_PUBLIQUE: "public", ECOLE_PRIVEE: "prive"},
    "cov_i_sexe": {1: "homme", 2: "femme"},
    "cov_i_cadre": {NON_CADRE: "non-cadre", CADRE: "cadre"},
}

# Secteur détaillé (« sect » du do-file).
SECT_AGRICOLE = 1
SECT_SALARIE_FORMEL = 2
SECT_SALARIE_INFORMEL = 3
SECT_CGU_COMMERCE_A = 4  # commerce/production de produits agro-alimentaires
SECT_CGU_COMMERCE_B = 5  # commerce/production d'autres produits
SECT_CGU_SERVICES = 6
SECT_PROFESSION_LIBERALE = 7
SECTS_INDEPENDANTS = [SECT_CGU_COMMERCE_A, SECT_CGU_COMMERCE_B, SECT_CGU_SERVICES, SECT_PROFESSION_LIBERALE]


def vide(index):
    return pd.Series(np.nan, index=index)


def entre(x, bas, haut):
    """bas <= x <= haut, faux si x manque."""
    return (x >= bas) & le(x, haut)


def lire_individus(enquete):
    individus = pd.read_stata(enquete / FICHIER_INDIVIDUS, convert_categoricals=False)
    # Le « use » du do-file ne retient pas milieu : il vient du fichier ménage.
    individus = individus.drop(columns=["milieu"])
    # Corrections ponctuelles du do-file : transfert reçu saisi avec un zéro de trop.
    cible = (individus.a07b == 771) & (individus.a08 == 2) & (individus.numpers == 12)
    individus.loc[cible, "ftr2"] = f32(individus.ftr2[cible] / 10)
    # Moins de 10 ans : pas de revenu hors emploi.
    individus.loc[lt(individus.b3, 10), "fr1"] = Source.NON_CONCERNE
    return individus.rename(columns={"b3": "age"})


def numeros_des_parents(individus):
    """cov_i_no_pere / cov_i_no_mere : numéro de membre de la personne quand elle est désignée comme père (b10) ou
    mère (b12) d'un membre dont un parent vit dans le ménage."""
    un_parent_present = (individus.b9 == ResidenceParent.DANS_LE_MENAGE) | (
        individus.b11 == ResidenceParent.DANS_LE_MENAGE
    )
    for numero_parent, nom in (("b10", "cov_i_no_pere"), ("b12", "cov_i_no_mere")):
        retenus = individus[numero_parent].notna() & un_parent_present
        parents = individus.loc[retenus, ["a07b", "a08", numero_parent]].drop_duplicates()
        parents = parents.rename(columns={numero_parent: "numpers"})
        parents[nom] = parents.numpers
        individus = individus.merge(parents, on=["a07b", "a08", "numpers"], how="left")
    return individus


def charges_annuelles(individus):
    """Charges e24a..e24j ramenées à l'année selon la périodicité déclarée."""
    multiplicateurs = {Periodicite.AN: 1, Periodicite.JOUR: 52 * 5, Periodicite.SEMAINE: 52, Periodicite.MOIS: 12}
    for x in "abcdefghij":
        annuel = vide(individus.index)
        for periodicite, multiplicateur in multiplicateurs.items():
            annuel = annuel.where(individus[f"e24{x}_2"] != periodicite, f32(individus[f"e24{x}_1"] * multiplicateur))
        annuel = annuel.where(annuel != 1e9, f32(annuel / 1e3))  # « correction akim »
        individus[f"e24{x}_annuel"] = annuel.fillna(0)
    return individus


def revenu_activite_annuel(individus):
    """e11a (revenu mensuel de l'activité principale) × 12, après les corrections ponctuelles du do-file."""
    corrections = [(277, 11, 2, 100), (291, 11, 2, 10), (310, 10, 1, 10), (680, 2, 2, 10)]
    for a07b, a08, numpers, diviseur in corrections:
        cible = (individus.a07b == a07b) & (individus.a08 == a08) & (individus.numpers == numpers)
        individus.loc[cible, "e11a"] = f32(individus.e11a[cible] / diviseur)
    return f32(individus.e11a * 12).fillna(0)


def secteurs(individus):
    """Statut (salarié, indépendant), secteur public, formalité, secteur détaillé et secteur de calage."""
    age, csp_enquete, e10, e18a, e19, e20 = (
        individus.age,
        individus.e12,
        individus.e10,
        individus.e18a,
        individus.e19,
        individus.e20,
    )
    age_actif = entre(age, AGE_ACTIF_MIN, AGE_ACTIF_MAX)
    profession_liberale = e19.isin(PROFESSIONS_LIBERALES)

    salarie_csp = le(csp_enquete, Csp.MANOEUVRE) | csp_enquete.isin([Csp.AIDE_FAMILIAL, Csp.APPRENTI])
    statut = vide(individus.index)  # 1 salarié, 2 indépendant
    statut[(salarie_csp | (e10 == ModePaiement.SALAIRE)) & age_actif] = 1
    statut[csp_enquete.isin([Csp.EMPLOYEUR, Csp.COMPTE_PROPRE]) & age_actif] = 2
    salarie, independant = statut == 1, statut == 2

    agricole = e20.isin(BRANCHES_AGRICOLES) | entre(e19, Profession.CULTIVATEUR, Profession.MARIN_PECHEUR)
    non_agricole_actif = ~agricole & age_actif

    public = vide(individus.index)
    employeur_public = (
        (e18a == TypeEntreprise.ADMINISTRATION)
        | (e20 == Branche.ADMINISTRATION_PUBLIQUE)
        | (e19 == Profession.AGENT_DE_POLICE)
        | entre(e19, Profession.MILITAIRE, Profession.AUTRE_PERSONNEL_ARMEE_SECURITE)
    )
    public[employeur_public & non_agricole_actif] = 1
    public[entre(e18a, TypeEntreprise.ENTREPRISE_PUBLIQUE, TypeEntreprise.MENAGE) & non_agricole_actif] = 0

    affilie = individus[["e13_1", "e13_2", "e13_3", "e13_4", "e13_5"]].eq(1).any(axis=1)  # IPRES, CSS…
    public_prive = vide(individus.index)
    public_prive[salarie & affilie & (public == 1)] = SECTEUR_PUBLIC
    public_prive[salarie & affilie & (public == 0)] = SECTEUR_PRIVE
    formel = vide(individus.index)
    formel[public_prive.notna()] = FORMEL
    formel[public_prive.isna() & salarie] = INFORMEL

    alimentaire = e20 == Branche.INDUSTRIES_ALIMENTAIRES
    autres_produits = (e20 != Branche.INDUSTRIES_ALIMENTAIRES) & le(e20, Branche.COMMERCE_DE_DETAIL)
    services = (e20 > Branche.COMMERCE_DE_DETAIL) & e20.notna()
    sect = vide(individus.index)
    sect[~agricole & salarie & (formel == FORMEL)] = SECT_SALARIE_FORMEL
    sect[~agricole & salarie & (formel == INFORMEL)] = SECT_SALARIE_INFORMEL
    sect[~agricole & independant & ~profession_liberale & alimentaire] = SECT_CGU_COMMERCE_A
    sect[~agricole & independant & ~profession_liberale & autres_produits] = SECT_CGU_COMMERCE_B
    sect[~agricole & independant & ~profession_liberale & services] = SECT_CGU_SERVICES
    sect[~agricole & independant & profession_liberale] = SECT_PROFESSION_LIBERALE
    sect[agricole] = SECT_AGRICOLE
    sect[lt(age, AGE_ACTIF_MIN)] = np.nan
    # « Tous les inclassables sont des indépendants » : codes repris tels quels du do-file (3, 4, 5, décalés d'un
    # cran par rapport aux indépendants classés : question ouverte).
    inclassable = sect.isna() & formel.isna() & (age > AGE_ACTIF_MIN) & age.notna() & ~profession_liberale
    sect[inclassable & alimentaire] = SECT_SALARIE_INFORMEL
    sect[inclassable & autres_produits] = SECT_CGU_COMMERCE_A
    sect[inclassable & services] = SECT_CGU_COMMERCE_B

    # recode e20 (1 2 5 = agriculture) (3 4 6/45 = industrie) (0 46/99 = services) ; autres valeurs recopiées.
    branche_agregee = recoder(
        e20,
        [
            (CALAGE_AGRICULTURE, e20.isin(BRANCHES_AGRICOLES)),
            (CALAGE_INDUSTRIE, e20.isin([3, 4]) | ((e20 >= 6) & (e20 <= Branche.CONSTRUCTION))),
            (
                CALAGE_SERVICE,
                (e20 == Branche.AUTRE) | ((e20 >= 46) & (e20 <= Branche.ORGANISATIONS_EXTRATERRITORIALES)),
            ),
        ],
    )
    non_agricole_classe = (sect >= SECT_SALARIE_FORMEL) & sect.notna()
    calage = vide(individus.index)
    calage[sect == SECT_AGRICOLE] = CALAGE_AGRICULTURE
    calage[non_agricole_classe & (branche_agregee == CALAGE_INDUSTRIE)] = CALAGE_INDUSTRIE
    calage[non_agricole_classe & (branche_agregee == CALAGE_SERVICE)] = CALAGE_SERVICE
    return pd.DataFrame(
        {"public": public, "public_prive": public_prive, "formel": formel, "sect": sect, "calage": calage}
    )


def revenus_hors_emploi(individus):
    """fr2a (montant) ventilé selon fr1 (source) ; montants aberrants (> 10 millions) remplacés par la moyenne."""
    source = individus.fr1
    montant = individus.fr2a.where(~source.isin([Source.NON_CONCERNE, Source.NON_DECLARE]))
    montant = montant.where(~((montant > REVENU_HORS_EMPLOI_PLAFOND) & montant.notna()), f32(montant.mean()))

    def par_source(*sources):
        return montant.where(source.isin(sources)).fillna(0)

    return {
        "commission": par_source(Source.COMMISSION_HONORAIRES),
        "retraite": par_source(Source.RETRAITE),
        "pension_invalidite": par_source(Source.PENSION_INVALIDITE),
        "location_immobiliere": par_source(Source.LOCATION_IMMOBILIERE),
        "location_vehicule": par_source(Source.LOCATION_VEHICULE),
        "autre": par_source(Source.AUTRE_NON_MONETAIRE, Source.AUTRE_MONETAIRE),
        "actions": par_source(Source.ACTIONS_OBLIGATIONS),
        "interets": par_source(Source.INTERETS),
    }


def transferts_recus(individus):
    """Transferts reçus (ftr2) selon l'expéditeur (ftr7) et sa résidence (ftr8)."""
    montant, expediteur, residence = individus.ftr2, individus.ftr7, individus.ftr8
    etranger = (residence > ResidenceExpediteur.RURAL) & residence.notna()
    senegal = le(residence, ResidenceExpediteur.RURAL)
    personne = expediteur.isin(EXPEDITEURS_PERSONNES)
    organisation = expediteur.isin(EXPEDITEURS_ORGANISATIONS)
    etat = expediteur == EXPEDITEUR_ETAT
    non_renseigne = expediteur.isna()  # expéditeur non renseigné : une personne

    def selon(condition):
        return montant.where(condition).fillna(0)

    # Reprise du do-file : pour un expéditeur non renseigné, le montant est réaffecté sans recodage des manquants
    # (un ftr2 manquant reste manquant, sans effet sur les sommes).
    return {
        "personnes_etranger": selon(etranger & personne).where(~(etranger & non_renseigne), montant),
        "personnes_senegal": selon(senegal & personne).where(~(senegal & non_renseigne), montant),
        "organisations_etranger": selon(etranger & organisation),
        "organisations_senegal": selon(senegal & organisation),
        "etat_etranger": selon(etranger & etat),
    }


def recoder(serie, correspondances):
    """``recode`` de Stata : les valeurs non citées sont recopiées."""
    sortie = serie.copy()
    for valeur, condition in correspondances:
        sortie[condition] = valeur
    return sortie


def covariables_individu(individus):
    lien_enquete, situation, classe_enquete, etablissement, csp_enquete = (
        individus.b1,
        individus.b4,
        individus.c9,
        individus.c10,
        individus.e12,
    )
    lien = vide(individus.index)
    for code in (LienParente.CHEF, LienParente.CONJOINT, LienParente.ENFANT, LienParente.PERE_MERE):
        lien[lien_enquete == code] = code
    lien[entre(lien_enquete, LienParente.FRERE_SOEUR, LienParente.AUTRE_PARENT)] = 5
    lien[lien_enquete == LienParente.NON_APPARENTE] = 6
    lien[lien_enquete == LienParente.DOMESTIQUE] = 7

    statut = vide(individus.index)
    statut[
        le(situation, SituationMatrimoniale.MARIE_4_EPOUSES_ET_PLUS) | (situation == SituationMatrimoniale.CONCUBINAGE)
    ] = MARIE
    statut[situation == SituationMatrimoniale.CELIBATAIRE] = CELIBATAIRE
    statut[situation.isin([SituationMatrimoniale.VEUF, SituationMatrimoniale.DIVORCE])] = VEUF_DIVORCE
    statut[situation.isna()] = NON_CONCERNE

    classe = vide(individus.index)
    classe[classe_enquete == Classe.MATERNELLE] = MATERNELLE
    classe[entre(classe_enquete, Classe.CI, Classe.CM2)] = PRIMAIRE
    classe[entre(classe_enquete, Classe.SIXIEME, Classe.TERMINALE)] = SECONDAIRE
    classe[entre(classe_enquete, Classe.SUPERIEUR_1RE_ANNEE, Classe.SUPERIEUR_6E_ANNEE_ET_PLUS)] = SUPERIEUR

    return pd.DataFrame(
        {
            "cov_i_lien_cm": lien,
            "cov_i_statut_matrimonial": statut,
            "cov_i_classe_frequente": classe,
            "cov_i_type_ecole": recoder(
                etablissement,
                [
                    (ECOLE_PUBLIQUE, etablissement == Etablissement.PUBLIC),
                    (
                        ECOLE_PRIVEE,
                        (etablissement >= Etablissement.FRANCO_ARABE) & (etablissement <= Etablissement.NON_DECLARE),
                    ),
                ],
            ),
            "cov_i_cadre": recoder(
                csp_enquete,
                [
                    (CADRE, csp_enquete.isin([Csp.CADRE_SUPERIEUR, Csp.CADRE_MOYEN])),
                    (NON_CADRE, (csp_enquete >= Csp.EMPLOYE_QUALIFIE) & (csp_enquete <= 99)),
                ],
            ),
            "cov_i_sexe": individus.b2,
        }
    )


def donnees_menage(enquete):
    menages = pd.read_stata(enquete / FICHIER_MENAGES, convert_categoricals=False)
    return pd.DataFrame(
        {
            "a07b": menages.a07b,
            "a08": menages.a08,
            "cov_m_urbain_rural": menages.milieu,
            # P2_1..P2_8 : montants reçus des programmes sociaux (nutrition, emploi des jeunes, bourses…).
            "transferts_sociaux": rowtotal(*[menages[c] for c in menages.columns if c.startswith("P2_")]),
            # I8_1..I8_3 : valeur des produits agricoles, d'élevage et de pêche autoconsommés.
            "autoconsommation": rowtotal(*[menages[c] for c in menages.columns if c.startswith("I8_")]),
        }
    )


def construire_revenus(enquete, consommation):
    """Table individuelle équivalente à TaxeIneq_inc_harm_SEN.dta (codes numériques ; étiquettes : ETIQUETTES)."""
    individus = charges_annuelles(numeros_des_parents(lire_individus(enquete)))
    impot_upi = individus.e24i_annuel  # e24i : impôts et taxes de l'unité de production
    contribuable = ((impot_upi > 0) & impot_upi.notna()).astype(float)
    revenu_activite = revenu_activite_annuel(individus)
    s = secteurs(individus)
    sect, public = s.sect, s.public
    hors_emploi = revenus_hors_emploi(individus)
    transferts = transferts_recus(individus)

    salaires_publics = f32(public * revenu_activite).where(sect == SECT_SALARIE_FORMEL).fillna(0)
    salaires_prives = f32((1 - public) * revenu_activite).where(sect == SECT_SALARIE_FORMEL).fillna(0)
    revenu_independant = revenu_activite.where(sect.isin(SECTS_INDEPENDANTS))
    secteur_activite = sect.where(sect <= SECT_SALARIE_INFORMEL)
    secteur_activite[sect.isin(SECTS_INDEPENDANTS)] = INDEPENDANT
    categorie_cgu = vide(individus.index)
    for categorie, code_sect in (
        (CGU_COMMERCE_PRODUCTION_A, SECT_CGU_COMMERCE_A),
        (CGU_COMMERCE_PRODUCTION_B, SECT_CGU_COMMERCE_B),
        (CGU_SERVICES, SECT_CGU_SERVICES),
    ):
        categorie_cgu[(secteur_activite == INDEPENDANT) & (sect == code_sect) & (contribuable == 1)] = categorie

    table = pd.concat(
        [
            pd.DataFrame(
                {
                    "a07b": individus.a07b,
                    "a08": individus.a08,
                    "numpers": individus.numpers,
                    "pond_i": individus.poids3_a,
                    "cov_m_region": individus.reg,
                    "cov_i_age": individus.age,
                    "cov_i_no_pere": individus.cov_i_no_pere,
                    "cov_i_no_mere": individus.cov_i_no_mere,
                    "cov_i_secteur_publique_prive": s.public_prive,
                    "cov_i_secteur_formel_informel": s.formel,
                    "cov_i_secteur_calage": s.calage,
                    "cov_i_secteur_activite": secteur_activite,
                    "cov_i_categorie_CGU": categorie_cgu,
                    "contribuable": contribuable,
                    "rev_i_salaires_formels": rowtotal(salaires_prives, salaires_publics),
                    "rev_i_salaires_informels": revenu_activite.where(sect == SECT_SALARIE_INFORMEL).fillna(0),
                    "rev_i_independants_taxe": revenu_independant.where(contribuable == 1).fillna(0),
                    "rev_i_independants_Ntaxe": revenu_independant.where(contribuable == 0).fillna(0),
                    "rev_i_agricoles": revenu_activite.where(sect == SECT_AGRICOLE).fillna(0),
                    "rev_i_locatifs": hors_emploi["location_immobiliere"],
                    "rev_i_pensions": hors_emploi["retraite"],
                    "rev_i_autres_revenus_capital": rowtotal(hors_emploi["actions"], hors_emploi["interets"]),
                    "rev_i_autres": rowtotal(
                        rowtotal(hors_emploi["commission"], hors_emploi["location_vehicule"], hors_emploi["autre"]),
                        individus.e14b,  # revenu de l'activité secondaire
                        individus.d5,  # prestations d'assurance maladie
                    ),
                    "rev_i_autres_transferts": rowtotal(
                        transferts["personnes_senegal"],
                        transferts["personnes_etranger"],
                        transferts["organisations_senegal"],
                        transferts["organisations_etranger"],
                        transferts["etat_etranger"],
                    ),
                    "bourse": individus.c12,
                    "pension_invalidite": hors_emploi["pension_invalidite"],
                }
            ),
            covariables_individu(individus),
        ],
        axis=1,
    )
    table["cov_m_taille"] = table.groupby(["a07b", "a08"]).a07b.transform("size").astype(float)

    table = table.merge(donnees_menage(enquete), on=["a07b", "a08"], how="inner")
    table["hh_id"] = chaine(table.a07b) + "0" + chaine(table.a08)
    table["pers_id"] = table.hh_id + "0" + chaine(table.numpers)

    loyer = consommation.loc[consommation.prod_id == PRODUIT_LOYER_IMPUTE, ["hh_id", "depense"]]
    # merge m:1 sans « keep » : un loyer sans individu donnerait une ligne sans personne (aucune en 2011).
    table = table.merge(loyer.rename(columns={"depense": "loyer_impute"}), on="hh_id", how="outer")
    par_durabilite = consommation.groupby(["hh_id", "durable"]).depense.sum().unstack("durable")
    non_durables, durables = par_durabilite.get(0.0), par_durabilite.get(1.0)
    conso = pd.DataFrame(
        {
            "cov_m_conso": non_durables,
            "cov_m_conso_inclu_equipement": rowtotal(non_durables, durables),
        }
    )
    table = table.merge(conso, left_on="hh_id", right_index=True, how="left")

    # Grandeurs du ménage réparties également entre ses membres.
    taille = table.cov_m_taille
    table["rev_i_autoconsommation"] = f32(table.autoconsommation / taille)
    table["rev_i_loyers_imputes"] = f32(table.loyer_impute / taille)
    table["rev_i_transferts_publics"] = rowtotal(
        table.bourse, table.pension_invalidite, f32(table.transferts_sociaux / taille)
    )
    # « secteur 3 à 6 » : seuls les codes 3 (salarié informel) et 4 (indépendant) existent.
    concerne = entre(table.cov_i_secteur_activite, SALARIE_INFORMEL, 6)
    table["cov_i_taxe_Ntaxe"] = np.where(
        (table.contribuable == 1) & concerne, 1, np.where((table.contribuable == 0) & concerne, 0, np.nan)
    )

    revenus = [c for c in table.columns if c.startswith("rev_i_")]
    for variable in revenus + ["cov_m_conso"]:
        table[variable] = corriger_aberrants(table[variable], SEUIL_ABERRANTS)
    for variable in revenus:
        table[variable] = f32(table[variable])
    colonnes = ["hh_id", "pers_id", "pond_i"] + [c for c in table.columns if c.startswith(("rev_i_", "cov_"))]
    return table[colonnes].reset_index(drop=True)
