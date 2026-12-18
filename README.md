# Retail Data Platform — TP1 à TP6

**Réalisé par Oumaima ATMANI**  

Ce projet reprend le cas pédagogique RetailMarket, de l'acquisition des données de vente jusqu'à leur restitution dans un tableau de bord Web. Les six TP s'appuient sur les mêmes données synthétiques, afin de comparer les résultats obtenus avec PostgreSQL, dbt et Spark.

## 1. Vue d'ensemble

| TP | Réalisation | Technologies |
|---|---|---|
| TP1 | Data Warehouse, contrôles qualité, modélisation en étoile et analyses | PostgreSQL, pandas, SQLAlchemy |
| TP2 | Transformations SQL, tests et documentation des modèles | dbt |
| TP3 | Data Lake Bronze / Silver / Gold et comparaison avec dbt | Spark, PySpark, Parquet |
| TP4 | API REST CRUD sur les produits et les magasins | Flask, Postman |
| TP5 | API analytique connectée au Data Warehouse | Flask, SQLAlchemy, PostgreSQL |
| TP6 | Dashboard interactif et validation des indicateurs | HTML, CSS, JavaScript, Chart.js |

```mermaid
flowchart TD
    A["PostgreSQL OLTP + fichiers CSV et JSON"] --> B["Python : acquisition et contrôles"]
    B --> C["PostgreSQL : staging"]
    C --> D["warehouse : faits et dimensions"]
    D --> E["serving : vues analytiques"]
    C --> F["dbt : modèles et tests"]
    A --> G["Data Lake : Bronze"]
    G --> H["Spark : Silver / Parquet"]
    H --> I["Spark : Gold / agrégations"]
    F --> J["Comparaison dbt / Spark"]
    I --> J
    E --> K["Flask : API analytique"]
    D --> K
    K --> L["Dashboard : Chart.js"]
    M["Flask : CRUD en mémoire, TP4"] -. préparation à REST .-> K
```

Le TP4 est un exercice REST autonome : il ne modifie pas les données du Data Warehouse. Les TP5 et TP6 réutilisent les données analytiques du TP1. Le TP3 constitue une chaîne de traitement parallèle, dont les résultats sont rapprochés de ceux de dbt.

## 2. Installation du projet

### Prérequis

- Windows PowerShell, Python 3 (Python 3.12 convient à l'environnement utilisé), Git.
- Docker Desktop démarré, avec Docker Compose.
- pgAdmin 4 ou DBeaver pour exécuter les scripts SQL.
- Un navigateur Web et, pour les tests REST, Postman ou PowerShell.
- Une connexion Internet pour télécharger les dépendances, les images Docker et la bibliothèque Chart.js.

Spark s'exécute dans Docker : aucune installation locale de Java ou de Hadoop n'est nécessaire.

### Récupération du dépôt

```powershell
git clone https://github.com/oumaimaatmani/retail-data-platform.git
cd retail-data-platform
```

Autre possibilité : sur GitHub, choisir **Code > Download ZIP**, extraire le dossier et ouvrir PowerShell à la racine contenant `docker-compose.yml`.

### Environnement Python

```powershell
python -m venv .venvDW
.\.venvDW\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si le fichier de dépendances provient encore du TP1, installer également :

```powershell
python -m pip install dbt-postgres flask
```

Les dépendances Python nécessaires sont `pandas`, `sqlalchemy`, `psycopg2-binary`, `faker`, `dbt-postgres` et `flask`.

Si l'activation est bloquée dans PowerShell :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venvDW\Scripts\Activate.ps1
```

### Démarrage de PostgreSQL

```powershell
docker compose up -d postgres
docker compose ps
python test_connection.py
```

Attendre que PostgreSQL soit prêt avant de lancer le test de connexion.

| Paramètre | Valeur |
|---|---|
| Hôte | localhost |
| Port | 5432 |
| Utilisateur | admin |
| Mot de passe | Celui défini dans `docker-compose.yml` |
| Base source | `retail_oltp` |
| Base analytique | `retail_dw` |

Les bases sont initialisées par Docker et le fichier `init/01-init.sql` lors de la première création du volume. Les identifiants du dépôt initial sont uniquement destinés à un environnement pédagogique local. Si la configuration est modifiée, adapter les scripts Python, le profil dbt et l'API en conséquence.

- **pgAdmin 4 :** enregistrer le serveur, sélectionner la base voulue, ouvrir Query Tool, puis ouvrir le script SQL.
- **DBeaver :** créer une connexion PostgreSQL avec les mêmes paramètres et ouvrir un éditeur SQL associé à la base voulue.

> Pour une nouvelle installation, suivre les TP ci-dessous dans l'ordre. Si l'entrepôt existe déjà, ne pas régénérer les données et ne pas réexécuter les scripts de création et de chargement sans vérification.

## 3. TP1 — Data Warehouse PostgreSQL

### Acquisition et qualité des données

Les cinq sources sont les tables `commandes` et `lignes_commandes` dans PostgreSQL, les clients dans un fichier JSON, et les produits et magasins dans deux fichiers CSV.

Depuis la racine, sur une installation neuve :

```powershell
python generate.py
python analyse_sources.py
```

Puis exécuter `sql/00-exploration.sql` dans la base **retail_oltp**.

Les contrôles portent sur les clés métier, les types, les valeurs manquantes, les doublons, les références entre sources et la validité des quantités, prix et coûts.

### Construction et alimentation

1. Dans **retail_dw**, exécuter `sql/01-schema.sql`.
2. Dans PowerShell, exécuter :

   ```powershell
   python ingest.py
   ```

   L'ingestion vérifie notamment qu'un doublon volontaire est rejeté, puis charge les données valides dans le schéma `staging`.

3. Dans **retail_dw**, exécuter les scripts SQL dans cet ordre :

| Script | Rôle |
|---|---|
| `02-chargement.sql` | Alimentation des dimensions et de la table de faits |
| `03-analyses.sql` | CA, volumes, marges, panier moyen, classements et agrégations |
| `04-serving.sql` | Création des six vues de restitution |
| `05-controles.sql` | Contrôles de volumétrie et de cohérence |

Tous ces fichiers sont dans `sql/`. Sélectionner un SELECT à la fois pour visualiser chaque résultat.

La modélisation retient le schéma en étoile : `fact_ventes` est reliée aux dimensions date, client, produit et magasin. Une ligne de fait correspond à une ligne de commande. Les montants sont calculés à partir du prix et du coût enregistrés lors de la transaction et non du catalogue actuel.

### Contrôles de référence

| Données | Lignes observées |
|---|---:|
| Commandes | 20 000 |
| Lignes de commande / faits de vente | 59 722 |
| Clients | 5 000 |
| Produits | 500 |
| Magasins | 20 |
| Dimension date | 730 |

Le nombre de faits doit être égal au nombre de lignes sources, sans incohérence sur la marge. Une seconde insertion des mêmes clés métier est rejetée par les contraintes UNIQUE : ce chargement n'est pas idempotent.

```sql
SELECT * FROM serving.kpi_global;
SELECT * FROM serving.ventes_par_categorie;
```

Les valeurs de référence de ce README correspondent aux données utilisées pendant les TP ; une nouvelle génération peut produire des résultats différents.

## 4. TP2 — Transformations avec dbt

Prérequis : le schéma `staging` du TP1 est alimenté.

Créer, si nécessaire, le profil local `%USERPROFILE%\.dbt\profiles.yml`. Le projet dbt est déjà initialisé dans le dépôt.

```yaml
retail_dbt:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      port: 5432
      user: admin
      password: "A_REMPLACER"
      dbname: retail_dw
      schema: dbt_retail
      threads: 2
```

Remplacer `A_REMPLACER` par le mot de passe PostgreSQL local. Le nom du profil doit correspondre à `profile:` dans `retail_dbt/dbt_project.yml`. Ne pas versionner ce fichier de configuration personnel.

```powershell
cd retail_dbt
dbt debug
dbt build
dbt test
```

| Modèle | Matérialisation |
|---|---|
| `stg_produits`, `stg_clients` | Vues |
| `ventes_enrichies` | Table |
| `ventes_par_categorie`, `ventes_par_produit` | Vues |

Les dépendances sont gérées avec `source()` et `ref()`. Les tests `unique` et `not_null` contrôlent les identifiants ; le test métier vérifie les quantités. S'assurer que `tests/quantites_valides.sql` porte bien l'extension `.sql` pour être découvert par dbt.

```powershell
dbt ls --resource-type test
dbt test --select quantites_valides
dbt docs generate
dbt docs serve --port 8081
```

Consulter [la documentation locale](http://localhost:8081) et le graphe de dépendances. Arrêter le serveur avec Ctrl+C, puis revenir à la racine avec `cd ..`.

Vérification dans **retail_dw** :

```sql
SELECT * FROM dbt_retail.ventes_par_categorie ORDER BY ca_total DESC;
SELECT * FROM dbt_retail.ventes_par_produit ORDER BY ca_total DESC LIMIT 10;
```

Quatre catégories et 500 produits sont attendus. Les CA par catégorie sont cohérents avec les vues de restitution du TP1.

## 5. TP3 — Data Lake Spark / Parquet

Depuis la racine :

```powershell
New-Item -ItemType Directory -Force datalake/bronze, datalake/silver, datalake/gold, datalake/comparaison | Out-Null
docker compose config --quiet
docker compose up -d spark
docker compose exec spark /opt/spark/bin/spark-submit spark/test_spark.py
```

Le service Spark du fichier Compose utilise l'image `spark:3.5.8-python3` et les dossiers du projet montés dans `/app`.

Exécuter le pipeline dans l'ordre suivant :

```powershell
python spark/01_bronze.py
docker compose exec spark /opt/spark/bin/spark-submit spark/02_silver.py
docker compose exec spark /opt/spark/bin/spark-submit spark/03_gold.py
docker compose exec spark /opt/spark/bin/spark-submit spark/04_comparaison.py
python spark/05_export_dbt.py
docker compose exec spark /opt/spark/bin/spark-submit spark/06_comparaison_dbt.py
```

- **Bronze :** acquisition des cinq sources au format brut.
- **Silver :** nettoyage, validation, conversion des types et stockage en Parquet.
- **Gold :** agrégations par catégorie, produit et magasin.
- **Comparaison :** vérification des volumes et des tailles Bronze / Silver, puis rapprochement des résultats Spark avec ceux de dbt.

| Comparaison Spark / dbt | Lignes | Anomalies constatées |
|---|---:|---:|
| CA, quantité et marge par catégorie | 4 | 0 |
| CA et quantité par produit | 500 | 0 |

La marge par produit n'a pas été comparée, car le modèle dbt correspondant ne la contient pas. L'extension HDFS, facultative, n'a pas été réalisée : les fichiers sont stockés localement dans `datalake/`.

## 6. TP4 — API REST : CRUD en mémoire

Lancer depuis la racine :

```powershell
python backend/app.py
```

Le serveur écoute sur `http://127.0.0.1:5000`. L'API gère deux ressources : produits et magasins, stockées en mémoire.

| Méthode | Route | Statut attendu |
|---|---|---|
| GET | `/api/produits` ou `/api/magasins` | 200 |
| GET | `/api/produits/<id>` ou `/api/magasins/<id>` | 200 ou 404 |
| POST | `/api/produits` ou `/api/magasins` | 201 ou 400 |
| PUT | `/api/produits/<id>` ou `/api/magasins/<id>` | 200, 400 ou 404 |
| DELETE | `/api/produits/<id>` ou `/api/magasins/<id>` | 204 ou 404 |

Dans Postman, préfixer les routes par `http://127.0.0.1:5000`. Pour POST et PUT, choisir **Body > raw > JSON**.

Exemple de création d'un produit :

```json
{"nom": "Clavier", "prix": 49.99}
```

Exemple de création d'un magasin :

```json
{"nom": "Retail Marseille", "ville": "Marseille"}
```

Utiliser l'identifiant retourné par POST pour tester GET, PUT et DELETE. Tester également une ressource inexistante, un corps incomplet et un prix nul ou négatif pour vérifier les erreurs 404 et 400. Les créations valides retournent 201.

Les modifications disparaissent au redémarrage : l'API du TP4 ne possède pas de persistance en base.

Arrêter ce serveur avec **Ctrl+C** avant de passer au TP5 (même port).

## 7. TP5 — API analytique connectée au Data Warehouse

Cette API, dans `backend/retail_api.py`, interroge le Data Warehouse via SQLAlchemy, principalement à partir des vues du schéma `serving`. Les routes analytiques sont en lecture seule. Les paramètres de requête sont transmis séparément au SQL, sans concaténation des valeurs saisies.

Vérifier que PostgreSQL est démarré et que les vues du TP1 existent :

```sql
SELECT * FROM serving.kpi_global;
SELECT * FROM serving.ventes_par_region;
SELECT * FROM serving.ventes_par_categorie;
SELECT * FROM serving.top_produits;
SELECT * FROM serving.performance_magasins;
```

Pour la version de l'API configurée par variable d'environnement, définir la connexion dans le terminal qui lance Flask (remplacer les identifiants par ceux de la base locale, et encoder le mot de passe pour une URL s'il contient des caractères réservés) :

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://admin:A_REMPLACER@localhost:5432/retail_dw"
python backend/retail_api.py
```

Si la connexion est déjà configurée directement dans une version locale de `retail_api.py`, vérifier qu'elle pointe vers `retail_dw`. Ne jamais publier un mot de passe réel ni un fichier `.env`.

### Tests avec Postman ou le navigateur

Toutes les routes suivantes utilisent GET, sur `http://127.0.0.1:5000`.

| URL relative | Résultat attendu |
|---|---|
| `/api/health` | Connexion PostgreSQL opérationnelle, HTTP 200 et `{"status":"OK"}` |
| `/api/kpi` | Indicateurs globaux |
| `/api/ventes/regions` | CA par région |
| `/api/ventes/regions?region=Île-de-France` | Résultat limité à la région |
| `/api/ventes/categories` | CA par catégorie |
| `/api/ventes/categories?categorie=Informatique` | Filtre catégorie |
| `/api/produits/top?limit=3` | Trois produits classés par quantité vendue |
| `/api/produits/top?limit=0` | HTTP 400 : limite invalide |
| `/api/produits/top?limit=11` | HTTP 400 : limite invalide |
| `/api/produits/top?limit=abc` | HTTP 400 : valeur non entière |
| `/api/magasins/performance?ville=Paris` | Magasins de Paris |

Dans Postman, saisir les filtres dans l'onglet Params si nécessaire (encodage automatique). Comparer les réponses JSON avec les résultats SQL. Si les montants numériques apparaissent entre guillemets dans le JSON, cela peut provenir de la sérialisation des valeurs décimales par Flask.

Exemple PowerShell, dans un autre terminal pendant que Flask tourne :

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health
Invoke-RestMethod http://127.0.0.1:5000/api/kpi
Invoke-RestMethod "http://127.0.0.1:5000/api/produits/top?limit=3"
```

Les contrôles portent sur l'accessibilité de la base, la validité des filtres, les limites du classement et la cohérence avec PostgreSQL.

## 8. TP6 — Dashboard Web interactif

Le fichier `backend/templates/dashboard.html` est servi par Flask. Le dashboard utilise JavaScript et Chart.js pour récupérer les données de l'API et les afficher, sans React ni Angular.

Le serveur du TP5 doit être en cours d'exécution :

```powershell
python backend/retail_api.py
```

Ne pas lancer une seconde instance du serveur s'il tourne déjà. Ouvrir :

**[Dashboard RetailMarket](http://127.0.0.1:5000/dashboard)**

Fonctionnalités réalisées :

- Quatre KPI : chiffre d'affaires, marge totale, nombre de commandes et panier moyen.
- Quatre graphiques : CA par catégorie, répartition régionale, top 10 des produits et CA par magasin.
- Filtre de région et tableau des magasins.
- Bouton d'actualisation qui relance les requêtes à l'API. Si les données et le filtre n'ont pas changé, les montants restent identiques.

Le filtre doit être transmis au backend pour recalculer les indicateurs sur la région sélectionnée, notamment le panier moyen (CA régional / nombre de commandes distinctes de la région). Un simple filtre visuel appliqué au dashboard ne suffit pas.

### Validation de bout en bout

Dans **retail_dw**, exécuter les requêtes de `sql/07-validation-dashboard.sql` si présent, ou utiliser directement :

```sql
SELECT chiffre_affaires, marge_totale, nombre_commandes, panier_moyen
FROM serving.kpi_global;

SELECT SUM(f.chiffre_affaires) AS chiffre_affaires,
       SUM(f.marge) AS marge_totale,
       COUNT(DISTINCT f.commande_id) AS nombre_commandes,
       ROUND(SUM(f.chiffre_affaires) /
             NULLIF(COUNT(DISTINCT f.commande_id), 0), 2) AS panier_moyen
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m USING (magasin_key)
WHERE m.region = 'Île-de-France';
```

Comparer chacune des valeurs avec le JSON de `/api/kpi` (sans filtre, puis avec `region=Île-de-France`) et avec le dashboard en sélectionnant la même région.

| KPI | Toutes les régions | Île-de-France |
|---|---:|---:|
| Chiffre d'affaires | 140 538 248,00 € | 27 993 366,00 € |
| Marge totale | 49 970 295,64 € | 9 971 639,92 € |
| Nombre de commandes | 20 000 | 3 995 |
| Panier moyen | 7 026,91 € | 7 007,10 € |

Ces résultats SQL sont les références du jeu de données utilisé dans les TP. Le panier moyen régional a été corrigé afin de distinguer les indicateurs globaux des indicateurs filtrés.

## 9. Organisation du dépôt

```text
retail-data-platform/
├── README.md
├── .gitignore
├── requirements.txt
├── docker-compose.yml
├── init/
│   └── 01-init.sql
├── data/                       # Sources CSV / JSON, générées par generate.py
├── generate.py
├── analyse_sources.py
├── test_connection.py
├── ingest.py
├── sql/                        # Scripts de création, chargement, analyses et contrôles
│   ├── 00-exploration.sql
│   ├── 01-schema.sql
│   ├── 02-chargement.sql
│   ├── 03-analyses.sql
│   ├── 04-serving.sql
│   └── 05-controles.sql
├── retail_dbt/
│   ├── dbt_project.yml
│   ├── models/
│   └── tests/
├── spark/
│   ├── test_spark.py
│   ├── 01_bronze.py
│   ├── 02_silver.py
│   ├── 03_gold.py
│   ├── 04_comparaison.py
│   ├── 05_export_dbt.py
│   └── 06_comparaison_dbt.py
├── datalake/                   # Sorties générées : bronze, silver, gold, comparaison
└── backend/
    ├── app.py                  # TP4 : API CRUD
    ├── retail_api.py           # TP5 / TP6 : API analytique
    └── templates/
        └── dashboard.html      # TP6 : interface Web
```

Les scripts de validation supplémentaires se trouvent dans `sql/`. Les comptes rendus présentent les réponses aux questions, les schémas de modélisation, les contrôles et les captures d'exécution. Ils peuvent être déposés dans `livrables/`.

Les environnements virtuels, les caches, les fichiers temporaires dbt, les sorties Spark et les profils contenant des mots de passe ne sont pas nécessaires au partage du code source. Ils peuvent être reconstruits en suivant ce guide.

## 10. Arrêt, reprise et résolution de problèmes

Arrêter Flask ou le serveur de documentation dbt par Ctrl+C. Depuis la racine :

```powershell
docker compose stop
```

Pour reprendre, activer l'environnement Python et démarrer les services nécessaires :

```powershell
.\.venvDW\Scripts\Activate.ps1
docker compose up -d postgres
```

Pour reprendre les traitements Spark : `docker compose up -d spark`. Pour le dashboard, redéfinir la variable de connexion si nécessaire et relancer `python backend/retail_api.py`. Il n'est pas nécessaire de recommencer tous les TP quand les données sont déjà présentes.

| Problème | Vérification |
|---|---|
| PostgreSQL inaccessible | Docker Desktop, `docker compose ps`, port 5432, identifiants et base |
| Erreur UNIQUE au chargement | Données déjà insérées ; vérifier l'entrepôt avant toute relance |
| Erreur YAML dbt | Indentation du profil et de `schema.yml` |
| Test métier dbt absent | Vérifier l'extension `.sql` et `dbt ls --resource-type test` |
| Spark inaccessible | `docker compose logs spark`, service et montage des dossiers |
| API inaccessible | Serveur Flask lancé et port 5000 libre |
| KPI filtrés incorrects | Vérifier le paramètre région et comparer avec la requête SQL régionale |
| Graphiques absents | Vérifier les réponses de l'API et l'accès au CDN Chart.js |

Ne pas utiliser `docker compose down -v` pour une simple reprise : cela supprime les volumes Docker, dont les données PostgreSQL du projet.

---

Dépôt GitHub : [oumaimaatmani/retail-data-platform](https://github.com/oumaimaatmani/retail-data-platform)

Documentation : [PostgreSQL](https://www.postgresql.org/docs/), [Pandas](https://pandas.pydata.org/docs/), [dbt](https://docs.getdbt.com/), [Spark](https://spark.apache.org/docs/), [Flask](https://flask.palletsprojects.com/), [SQLAlchemy](https://docs.sqlalchemy.org/) et [Chart.js](https://www.chartjs.org/docs/).
