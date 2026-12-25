# Backlog — publication PyPI (ouvert le 14/12/2026)

- [ ] **Alerte PyPI du 13/12/2026** : le jeton `GITHUB_OPENFISCA-SENEGAL` du compte `openfisca-bot` a servi à
  publier OpenFisca-Senegal alors que le projet a un éditeur de confiance (Trusted Publisher). Cause, vérifiée
  le 14/12 : `.github/workflows/publish.yml` passe encore `user: __token__` et
  `password: ${{ secrets.PYPI_TOKEN_OPENFISCA_BOT }}`.
  Correctif : retirer `user`/`password`, ajouter au job `permissions: id-token: write` (et l'environnement
  déclaré dans l'éditeur de confiance s'il y en a un) ; puis supprimer le jeton sur pypi.org (compte
  openfisca-bot) et le secret du dépôt. PR à proposer ; rien poussé.
- 14/12 : éditeur de confiance configuré sur PyPI par Mahdi. Correctif commité et poussé (PR #120, https://github.com/openfisca/openfisca-senegal/pull/120), depuis le worktree
  `~/projets/openfisca-senegal-wt-pypi` (branche `trusted-publishing`, depuis origin/master d92d3fe) :
  `permissions: contents: read, id-token: write`, bloc `with: user/password` retiré. `.github/*` est ignoré
  par `has-functional-changes.sh` : ni version ni CHANGELOG à changer ; la publication de confiance ne sera
  donc éprouvée qu'à la prochaine release fonctionnelle. Ensuite seulement : supprimer le jeton
  `GITHUB_OPENFISCA-SENEGAL` (pypi.org, compte openfisca-bot) et le secret `PYPI_TOKEN_OPENFISCA_BOT`.
- 14/12 14 h : PR #121 (0.19.1) mergée, release 0.19.1, publication par OIDC réussie, secret PYPI_TOKEN_OPENFISCA_BOT supprimé du dépôt. Reste (Mahdi) : supprimer le jeton GITHUB_OPENFISCA-SENEGAL sur pypi.org (compte openfisca-bot).
