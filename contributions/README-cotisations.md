# Contribution sourcée — références CGI + cotisations sociales (repères → modèle)

Produit par `contributions/appliquer_references_et_cotisations.py`. **Local, prêt pour une PR**
(le *remote* est l'organisation upstream ; non poussé).

## 1. Références ajoutées (paramètres existants, valeurs inchangées)
`metadata.reference` ajouté à **33 fichiers** non sourcés — quotient familial (`nombre_de_parts/*`)
et réductions pour charge de famille — pointant le **CGI (loi n° 2012-31 du 31/12/2012), art. 174**
(174.1 réductions, 174.2 demi-parts, 174.4 plafond 5 parts ; plafond 43 % : loi 2022-19). Valeurs
du modèle **vérifiées concordantes** avec le texte (CGI annoté 2023, art. 173-178).

## 2. Cotisations sociales ajoutées (nouvel arbre `prelevements_sociaux/`)
Cadre : **Code de la sécurité sociale, loi n° 73-37 du 31/07/1973**. Taux **vérifiés via CLEISS**
(état 2026) ; **les décrets fixant les taux/plafonds n'ont pas été consultés → `à reconstituer`**
(marqué dans chaque fichier).

| Paramètre | Valeur | Statut source |
|---|---|---|
| IPRES régime général — patronal / salarial | 8,4 % / 5,6 % | taux CLEISS vérifié ; décret à reconstituer |
| IPRES régime général — plafond mensuel | 432 000 FCFA | CA IPRES 25/02/2022 (annoncé), texte à reconstituer |
| IPRES cadres — patronal / salarial | 3,6 % / 2,4 % | CLEISS ; assiette 432 000–1 296 000 |
| CSS prestations familiales — taux / plafond | 7 % / 63 000 FCFA | CLEISS ; décret à reconstituer |
| CSS accidents du travail — min / max | 1 % / 5 % (selon risque) | CLEISS ; barème par décret à reconstituer |

## À reconstituer (sources non ouvertes)
- Décret fixant les taux et plafonds CSS (7 % / 63 000).
- Acte fondateur de l'IPRES et règlement fixant 14 % / 6 %.
- Décision du CA de l'IPRES du 25/02/2022 (plafonds 432 000 / 1 296 000).

## Sources ouvertes (vérifiées)
- CGI annoté janv. 2023 (art. 173-178). Code de la sécurité sociale, loi 73-37 (vie-publique.sn).
- CLEISS (régime et cotisations Sénégal, 2026) ; CIPRES (fiche CSS).
