"""Nomenclature des variables de l'ESPS 2011 (ANSD) utilisées par la préparation des données.

Les libellés sont ceux des étiquettes de valeurs des fichiers bruts (``Individus_echantillon_réduit.dta``,
``Ménage_Complet_echantillon_réduit.dta``, ``equipement.dta``). Les regroupements (``PROFESSIONS_LIBERALES``…) sont ceux
du do-file TaxIneq ; quand le libellé de l'enquête et le commentaire du do-file divergent, c'est noté.
"""

from enum import IntEnum

# Fichiers bruts.
FICHIER_INDIVIDUS = "Individus_echantillon_réduit.dta"
FICHIER_MENAGES = "Ménage_Complet_echantillon_réduit.dta"
FICHIER_EQUIPEMENTS = "equipement.dta"


class LienParente(IntEnum):
    """b1 — lien de parenté avec le chef de ménage."""

    CHEF = 1
    CONJOINT = 2
    ENFANT = 3
    PERE_MERE = 4
    FRERE_SOEUR = 5
    NEVEU_NIECE = 6
    GRAND_PARENT = 7
    BEAU_PARENT = 8
    BEAU_FILS_BELLE_FILLE = 9
    PETIT_ENFANT = 10
    AUTRE_PARENT = 11
    DOMESTIQUE = 12
    NON_APPARENTE = 13


class SituationMatrimoniale(IntEnum):
    """b4 — 1 à 5 : marié (monogame, puis rang d'épouse)."""

    MARIE_MONOGAME = 1
    MARIE_4_EPOUSES_ET_PLUS = 5
    CELIBATAIRE = 6
    VEUF = 7
    DIVORCE = 8
    CONCUBINAGE = 9


class ResidenceParent(IntEnum):
    """b9 (père), b11 (mère) — où vit le parent biologique."""

    DANS_LE_MENAGE = 1


class Classe(IntEnum):
    """c9 — classe fréquentée actuellement (2 à 7 : CI à CM2 ; 8 à 14 : 6e à terminale ; 15 à 20 : supérieur)."""

    MATERNELLE = 1
    CI = 2
    CM2 = 7
    SIXIEME = 8
    TERMINALE = 14
    SUPERIEUR_1RE_ANNEE = 15
    SUPERIEUR_6E_ANNEE_ET_PLUS = 20


class Etablissement(IntEnum):
    """c10 — type d'établissement (2 à 6 : privé ou communautaire ; 9 : non déclaré)."""

    PUBLIC = 1
    FRANCO_ARABE = 2
    NON_DECLARE = 9


class RaisonInactivite(IntEnum):
    """e7 — raison principale de ne pas avoir travaillé."""

    ELEVE_ETUDIANT = 7


class ModePaiement(IntEnum):
    """e10 — mode de paiement du travail principal."""

    SALAIRE = 1


class CategorieSocioprofessionnelle(IntEnum):
    """e12."""

    CADRE_SUPERIEUR = 1
    CADRE_MOYEN = 2
    EMPLOYE_QUALIFIE = 3
    MANOEUVRE = 5
    EMPLOYEUR = 6
    COMPTE_PROPRE = 7
    AIDE_FAMILIAL = 8
    APPRENTI = 9


class TypeEntreprise(IntEnum):
    """e18a — 2 à 8 : entreprise publique, privée, associative ou ménage."""

    ADMINISTRATION = 1
    ENTREPRISE_PUBLIQUE = 2
    MENAGE = 8


class Branche(IntEnum):
    """e20 — branche d'activité principale (nomenclature des produits)."""

    AUTRE = 0
    AGRICULTURE_ELEVAGE = 1
    SYLVICULTURE = 2
    PECHE = 5
    INDUSTRIES_ALIMENTAIRES = 15
    CONSTRUCTION = 45
    COMMERCE_DE_DETAIL = 52
    ADMINISTRATION_PUBLIQUE = 75
    ORGANISATIONS_EXTRATERRITORIALES = 99


BRANCHES_AGRICOLES = [Branche.AGRICULTURE_ELEVAGE, Branche.SYLVICULTURE, Branche.PECHE]


class Profession(IntEnum):
    """e19 — profession (extraits)."""

    ARCHITECTE = 62
    URBANISTE = 63
    GEOMETRE = 84
    ARCHITECTES_INGENIEURS_NCA = 85
    MEDECIN_GENERALISTE = 103
    MEDECIN_SPECIALISTE = 104
    DENTISTE = 105
    VETERINAIRE = 106
    EXPERT_COMPTABLE = 123
    AVOCAT = 128
    AGENT_DE_POLICE = 339
    CULTIVATEUR = 445  # 445 à 455 : professions agricoles, jusqu'à…
    MARIN_PECHEUR = 455
    MILITAIRE = 545  # 545 à 549 : armée et sécurité, jusqu'à…
    AUTRE_PERSONNEL_ARMEE_SECURITE = 549


PROFESSIONS_LIBERALES = [
    Profession.MEDECIN_GENERALISTE,
    Profession.MEDECIN_SPECIALISTE,
    Profession.DENTISTE,
    Profession.VETERINAIRE,
    Profession.ARCHITECTE,
    Profession.URBANISTE,
    Profession.EXPERT_COMPTABLE,
    Profession.GEOMETRE,
    Profession.ARCHITECTES_INGENIEURS_NCA,
    Profession.AVOCAT,
]


class Periodicite(IntEnum):
    """e24*_2 — périodicité des charges déclarées."""

    JOUR = 1
    SEMAINE = 2
    MOIS = 3
    AN = 4


class SourceRevenuHorsEmploi(IntEnum):
    """fr1 — principale source de revenu hors emploi et hors transfert."""

    COMMISSION_HONORAIRES = 1
    RETRAITE = 2
    PENSION_INVALIDITE = 3
    LOCATION_IMMOBILIERE = 4
    LOCATION_VEHICULE = 5
    AUTRE_NON_MONETAIRE = 6
    ACTIONS_OBLIGATIONS = 7
    INTERETS = 8
    AUTRE_MONETAIRE = 9
    NON_CONCERNE = 97
    NON_DECLARE = 99


class Expediteur(IntEnum):
    """ftr7 — lien avec l'expéditeur principal d'un transfert reçu (libellés de l'enquête).

    Le do-file range 1 à 6 et 11 parmi les personnes, 7, 8 et 10 parmi les organisations, 9 parmi l'État, et commente
    11 comme « conjoint », 9 comme « État ». Les libellés de l'enquête donnent 2 = conjoint, 7 = personne sans lien,
    9 = Église/Mosquée, 10 = État, 11 = entreprise privée. Question ouverte : le do-file suit-il une autre version du
    codage ? Le regroupement du do-file est reproduit tel quel (EXPEDITEURS_*).
    """

    PERE_MERE = 1
    CONJOINT = 2
    FILS_FILLE = 3
    FRERE_SOEUR = 4
    BEAU_PARENT = 5
    AUTRE_PARENT = 6
    PERSONNE_SANS_LIEN = 7
    ONG_ASSOCIATION = 8
    EGLISE_MOSQUEE = 9
    ETAT_COLLECTIVITES = 10
    ENTREPRISE_PRIVEE = 11


# Regroupements du do-file (voir Expediteur).
EXPEDITEURS_PERSONNES = [1, 2, 3, 4, 5, 6, 11]
EXPEDITEURS_ORGANISATIONS = [7, 8, 10]
EXPEDITEUR_ETAT = 9


class ResidenceExpediteur(IntEnum):
    """ftr8 — 1 à 3 : Sénégal ; 4 à 8 : étranger ; 9 : non déclaré (compté à l'étranger par le do-file)."""

    DAKAR = 1
    RURAL = 3
    AFRIQUE = 4
    NON_DECLARE = 9


class StatutOccupation(IntEnum):
    """h2 — statut d'occupation du logement (3 et plus : non propriétaire)."""

    PROPRIETAIRE_SANS_TITRE = 1
    PROPRIETAIRE_AVEC_TITRE = 2
    LOCATAIRE = 3
