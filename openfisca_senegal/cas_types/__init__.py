"""Cas types canoniques : ménages fictifs définis par leurs seuls attributs législatifs.

Les définitions (``canoniques.yaml``) donnent les salaires bruts et la pension brute en multiples du SMIG
mensuel (``marche_travail.smig_horaire`` × ``marche_travail.duree_mensuelle_reference`` au 1er janvier de
l'année simulée), la composition du ménage, le statut marital et la qualité de cadre. :func:`situation` les
traduit en situation OpenFisca (variables natives : ``salaire_brut``, ``pension_retraite_brut``,
``statut_marital``, ``est_cadre``, ``conjoint_a_des_revenus``) ; le reste (cotisations, nombre de parts,
impôt) est calculé par le modèle.

Un cas amendé est un cas de base plus des modifications explicites :
``situation("couple_2_enfants", 2011, salaires_smig=[3, 1])``.

Limite connue (0.19) : à partir de 2013, ``impot_revenus`` lit ``impot_avant_reduction_famille``, qui prend
``salaire`` et ``pension_retraite`` (montants de l'enquête) et non ``salaire_imposable`` : l'impôt des cas
types (qui ne posent que les montants bruts) y est nul. Les cas types valent pour les revenus d'avant 2013
(droit proportionnel + droit progressif) tant que cette formule n'est pas reprise.
"""

from __future__ import annotations

from pathlib import Path

import yaml

FICHIER = Path(__file__).with_name("canoniques.yaml")
STATUTS = ("celibataire", "veuf_divorce")
CHAMPS = {"libelle", "salaires_smig", "pension_smig", "nombre_enfants", "cadre", "statut"}
DEFAUTS = {"pension_smig": 0, "nombre_enfants": 0, "cadre": False, "statut": "celibataire"}


def definitions() -> dict[str, dict]:
    """Définitions canoniques, valeurs par défaut comprises, dans l'ordre du fichier."""
    brutes = yaml.safe_load(FICHIER.read_text(encoding="utf-8"))
    return {nom: valider(nom, {**DEFAUTS, **cas}) for nom, cas in brutes.items()}


def valider(nom: str, cas: dict) -> dict:
    """Contrôle un cas (champs connus, montants positifs) ; lève ``ValueError``."""
    inconnus = set(cas) - CHAMPS
    if inconnus:
        raise ValueError(f"{nom} : champs inconnus {sorted(inconnus)}")
    if cas["statut"] not in STATUTS:
        raise ValueError(f"{nom} : statut {cas['statut']!r} inconnu (attendu : {STATUTS} ; un couple est marié)")
    salaires = cas["salaires_smig"]
    if len(salaires) not in (1, 2):
        raise ValueError(f"{nom} : un ou deux salaires attendus (personne de référence, conjoint)")
    if min(salaires) < 0 or cas["pension_smig"] < 0 or cas["nombre_enfants"] < 0:
        raise ValueError(f"{nom} : montants et nombre d'enfants positifs attendus")
    if int(cas["nombre_enfants"]) != cas["nombre_enfants"]:
        raise ValueError(f"{nom} : nombre d'enfants entier attendu")
    return cas


def smig_mensuel(tax_benefit_system, annee: int) -> float:
    """SMIG mensuel au 1er janvier de ``annee`` (taux horaire × durée mensuelle de référence)."""
    marche_travail = tax_benefit_system.parameters(f"{annee}-01-01").marche_travail
    return float(marche_travail.smig_horaire * marche_travail.duree_mensuelle_reference)


def situation(nom: str, annee: int, tax_benefit_system=None, **modifications) -> dict:
    """Situation OpenFisca (entités) du cas ``nom`` pour l'année ``annee``, amendée par ``modifications``
    (champs de ``canoniques.yaml``)."""
    if tax_benefit_system is None:
        from openfisca_senegal import CountryTaxBenefitSystem

        tax_benefit_system = CountryTaxBenefitSystem()
    cas = valider(nom, {**definitions()[nom], **modifications})
    smig = smig_mensuel(tax_benefit_system, annee)
    an = str(annee)
    couple = len(cas["salaires_smig"]) == 2
    salaires = [12 * multiple * smig for multiple in cas["salaires_smig"]]
    pension = 12 * cas["pension_smig"] * smig
    statut = "marie" if couple else cas["statut"]

    def adulte(age: int, male: bool, salaire: float, autre_revenu: float, cadre: bool, pension: float = 0.0):
        individu = {
            "date_naissance": {"ETERNITY": f"{annee - age}-01-01"},
            "statut_marital": {an: statut},
            "salaire_brut": {an: salaire},
            "est_cadre": {an: cadre},
            "conjoint_a_des_revenus": {an: couple and autre_revenu > 0},
        }
        if pension > 0:
            individu["pension_retraite_brut"] = {an: pension}
        return individu

    individus = {
        "reference": adulte(
            67 if pension > 0 else 40,
            True,
            salaires[0],
            salaires[1] if couple else 0.0,
            bool(cas["cadre"]),
            pension,
        )
    }
    menage = {"personne_de_reference": ["reference"], "enfants": []}
    if couple:
        individus["conjoint"] = adulte(38, False, salaires[1], salaires[0] + pension, False)
        menage["conjoint"] = ["conjoint"]
    for i in range(int(cas["nombre_enfants"])):
        enfant = f"enfant_{i + 1}"
        individus[enfant] = {"date_naissance": {"ETERNITY": f"{annee - 2 * i - 3}-12-15"}}
        menage["enfants"].append(enfant)
    return {"persons": individus, "households": {"menage": menage}}
