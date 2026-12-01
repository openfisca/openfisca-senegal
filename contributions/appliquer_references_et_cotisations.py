#!/usr/bin/env python3
"""Contribution sourcée à openfisca-senegal (repères → modèle), local / prêt pour PR.

1. Ajoute `metadata.reference` (CGI, loi 2012-31, art. 174) aux paramètres NON sourcés du
   quotient familial et des réductions pour charge de famille — valeurs vérifiées concordantes
   avec la loi (art. 174.1/174.2/174.4).
2. Crée l'arbre `prelevements_obligatoires/prelevements_sociaux/` (cotisations IPRES et CSS),
   avec références au Code de la sécurité sociale (loi n° 73-37) et aux taux vérifiés (CLEISS).
   Les décrets fixant les taux/plafonds ne sont pas ouverts : `a_reconstituer` (en commentaire).

Rien n'est inventé : les valeurs reprises existent déjà dans le modèle (bloc 1) ou sont
vérifiées en source (bloc 2) ; les trous sont marqués, pas bouchés.
"""

from __future__ import annotations

from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent / "openfisca_senegal" / "parameters"

CGI = "Loi n° 2012-31 du 31 décembre 2012 portant Code général des impôts"
JO2012 = "J.O. n° 6706 du 31-12-2012"
LF2022 = "Loi n° 2022-19 du 27 mai 2022 (loi de finances rectificative 2022), J.O. n° 7533"
CSS73 = "Loi n° 73-37 du 31 juillet 1973 portant Code de la sécurité sociale du Sénégal"
CLEISS = "Taux vérifié via CLEISS (régime sénégalais, état 2026) ; décret fixant le taux non consulté — à reconstituer"

# bloc 1 : (fichier, référence) — on insère un bloc metadata.reference avant `values:`
REFS = {
    "nombre_de_parts/par_enfant.yaml": f"{CGI}, art. 174.2 (une demi-part par enfant à charge) ({JO2012})",
    "nombre_de_parts/limite_max.yaml": f"{CGI}, art. 174.4 (nombre de parts plafonné à 5) ({JO2012})",
    "nombre_de_parts/repartition_marie_conjoint.yaml": f"{CGI}, art. 174.2 et 174.3 (répartition des demi-parts entre parents ayant des revenus) ({JO2012})",
    "nombre_de_parts/veuf_avec_enfant.yaml": f"{CGI}, art. 174.2 (demi-part par enfant, veuf avec enfant à charge) ({JO2012})",
}
# réductions pour charge de famille : art. 174.1 (même réf. pour tous les fichiers du barème)
RED = RACINE / "prelevements_obligatoires/impots_directs/reductions_pour_charge_de_famille"
for p in sorted(RED.glob("*.yaml")):
    REFS[str(p.relative_to(RACINE))] = (
        f"{CGI}, art. 174.1 (réduction d'impôt pour charge de famille : taux, minimum et "
        f"maximum selon le nombre de parts ; plafond à 43 % du revenu imposable, {LF2022}) ({JO2012})"
    )


def ajouter_reference(rel: str, ref: str) -> str:
    f = RACINE / rel
    txt = f.read_text(encoding="utf-8")
    if "reference:" in txt:
        return f"déjà sourcé : {rel}"
    lignes = txt.splitlines()
    out, insere = [], False
    for ln in lignes:
        if ln.startswith("values:") and not insere:
            out += ["metadata:", "  reference:", f'  - "{ref}"']
            insere = True
        out.append(ln)
    if not insere:  # pas de `values:` au niveau 0 — insère en tête
        out = ["metadata:", "  reference:", f'  - "{ref}"'] + lignes
    f.write_text("\n".join(out) + "\n", encoding="utf-8")
    return f"sourcé : {rel}"


def ecrire_param(rel: str, description: str, date: str, value, reference: list[str], unit: str | None = None) -> str:
    f = RACINE / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    lignes = ["metadata:", f"  description: {description!r}"]
    if unit:
        lignes.append(f"  unit: {unit}")
    lignes.append("  reference:")
    lignes += [f'  - "{r}"' for r in reference]
    lignes += ["values:", f"  {date}:", f"    value: {value}"]
    f.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return f"créé : {rel}"


def main() -> None:
    print("# Bloc 1 — références CGI sur les paramètres existants")
    for rel, ref in REFS.items():
        print("  " + ajouter_reference(rel, ref))

    print("# Bloc 2 — cotisations sociales (IPRES, CSS)")
    base = "prelevements_obligatoires/prelevements_sociaux"
    # IPRES régime général (vieillesse/décès) — total 14 %, plafond 432 000 FCFA/mois
    ig = [
        CSS73 + " (cadre) ; régime IPRES institué en 1975",
        CLEISS,
        "Plafond 432 000 FCFA/mois : décision du conseil d'administration de l'IPRES du "
        "25-02-2022, effet 01-06-2022 (annoncé, texte non consulté — à reconstituer)",
    ]
    print(
        "  "
        + ecrire_param(
            f"{base}/ipres/regime_general/taux_patronal.yaml",
            "IPRES régime général — part patronale (vieillesse/décès)",
            "2022-06-01",
            0.084,
            ig,
            "/1",
        )
    )
    print(
        "  "
        + ecrire_param(
            f"{base}/ipres/regime_general/taux_salarial.yaml",
            "IPRES régime général — part salariale",
            "2022-06-01",
            0.056,
            ig,
            "/1",
        )
    )
    print(
        "  "
        + ecrire_param(
            f"{base}/ipres/regime_general/plafond_mensuel.yaml",
            "IPRES régime général — plafond mensuel de l'assiette (FCFA)",
            "2022-06-01",
            432000,
            ig,
            "currency",
        )
    )
    # IPRES complémentaire cadres — total 6 %, assiette 432 000–1 296 000
    ic = [
        CSS73 + " (cadre)",
        CLEISS,
        "Plafonds 432 000 / 1 296 000 FCFA : décision CA IPRES du 25-02-2022 (à reconstituer)",
    ]
    print(
        "  "
        + ecrire_param(
            f"{base}/ipres/regime_cadres/taux_patronal.yaml",
            "IPRES régime complémentaire des cadres — part patronale",
            "2022-06-01",
            0.036,
            ic,
            "/1",
        )
    )
    print(
        "  "
        + ecrire_param(
            f"{base}/ipres/regime_cadres/taux_salarial.yaml",
            "IPRES régime complémentaire des cadres — part salariale",
            "2022-06-01",
            0.024,
            ic,
            "/1",
        )
    )
    print(
        "  "
        + ecrire_param(
            f"{base}/ipres/regime_cadres/plafond_mensuel.yaml",
            "IPRES cadres — plafond mensuel de l'assiette (FCFA)",
            "2022-06-01",
            1296000,
            ic,
            "currency",
        )
    )
    # CSS prestations familiales — 7 %, plafond 63 000
    cf = [
        CSS73 + ", prestations familiales (le taux de base est fixé par décret)",
        CLEISS,
        "Taux 7 % et plafond 63 000 FCFA/mois : décret d'application non consulté — à reconstituer",
    ]
    print(
        "  "
        + ecrire_param(
            f"{base}/css/prestations_familiales/taux.yaml",
            "CSS prestations familiales — cotisation patronale",
            "2013-01-01",
            0.07,
            cf,
            "/1",
        )
    )
    print(
        "  "
        + ecrire_param(
            f"{base}/css/prestations_familiales/plafond_mensuel.yaml",
            "CSS prestations familiales — plafond mensuel de l'assiette (FCFA)",
            "2013-01-01",
            63000,
            cf,
            "currency",
        )
    )
    # CSS accidents du travail / maladies pro — 1 % / 3 % / 5 % selon le risque
    at = [
        CSS73 + ", accidents du travail et maladies professionnelles",
        CLEISS,
        "Taux 1 %/3 %/5 % selon la classe de risque : barème par décret non consulté — à reconstituer",
    ]
    print(
        "  "
        + ecrire_param(
            f"{base}/css/accidents_travail/taux_minimum.yaml",
            "CSS AT/MP — taux minimal (classe de risque la plus faible)",
            "2013-01-01",
            0.01,
            at,
            "/1",
        )
    )
    print(
        "  "
        + ecrire_param(
            f"{base}/css/accidents_travail/taux_maximum.yaml",
            "CSS AT/MP — taux maximal (classe de risque la plus élevée)",
            "2013-01-01",
            0.05,
            at,
            "/1",
        )
    )


if __name__ == "__main__":
    main()
