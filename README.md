# TP 1 — RetailMarket | Oumaima ATMANI
## Exécution Windows / pgAdmin 4
1. Ouvrir Docker Desktop et un terminal à la racine : `docker compose up -d`, puis `docker compose ps`.
2. `python -m venv .venvDW` puis `.venvDW\Scripts\Activate.ps1` et `python -m pip install -r requirements.txt`.
3. `python test_connection.py`. Si vous avez déjà vos données, gardez-les et copiez vos trois fichiers CSV/JSON dans data/. Sinon `python generate.py` (recrée les tables OLTP du TP).
4. pgAdmin : serveur localhost, port 5432, utilisateur admin, mot de passe admin123 (local uniquement). Ouvrir Query Tool sur retail_oltp, ouvrir sql/00-exploration.sql et exécuter.
5. `python analyse_sources.py`.
6. Consulter le modèle dans le Word. Ouvrir Query Tool sur retail_dw, exécuter sql/01-schema.sql une seule fois.
7. Terminal : `python ingest.py` (test du doublon sur une copie, puis ingestion des données valides).
8. pgAdmin retail_dw : exécuter sql/02-chargement.sql une seule fois, puis sql/03-analyses.sql, sql/04-serving.sql et sql/05-controles.sql. Sélectionner chaque SELECT séparément pour afficher son résultat et prendre une capture.
9. Compléter le Word avec les captures et résultats réels. Attendus : 730 dates, 5000 clients, 500 produits, 20 magasins, autant de faits que de lignes sources, 0 incohérence.
10. `docker compose stop` conserve les données.
Ne pas relancer 01 ou 02 sur un entrepôt déjà chargé : les contraintes empêchent les doublons. En cas d'erreur transactionnelle, exécuter ROLLBACK; avant de corriger. Ne pas supprimer le volume existant.
Les scripts sont préparés pour PostgreSQL 17 ; exécution serveur non vérifiée dans cet environnement. Les données de référence sont générées à l'étape 3, non fournies comme résultats observés.
