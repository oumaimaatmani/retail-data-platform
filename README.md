
# RetailMarket — Data Warehouse

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Python](https://img.shields.io/badge/Python-3-3776AB)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)
![SQL](https://img.shields.io/badge/SQL-Analytics-orange)

## 1. Présentation

Ce projet consiste à concevoir et implémenter un Data Warehouse pour RetailMarket, une entreprise fictive spécialisée dans la distribution.

L'objectif est de centraliser les données commerciales, de garantir leur qualité et de faciliter leur exploitation décisionnelle.

Le projet couvre les étapes suivantes :

- Génération des données synthétiques.
- Analyse des sources de données.
- Modélisation dimensionnelle.
- Ingestion et contrôle qualité.
- Chargement du Data Warehouse.
- Analyses SQL et opérations OLAP.
- Création des vues de restitution.
- Validation finale des données.

## 2. Architecture

Le projet repose sur une architecture ELT (Extract, Load, Transform).

```text
Sources de données
PostgreSQL / CSV / JSON
          |
          v
   Ingestion Python
          |
          v
       STAGING
          |
          v
      WAREHOUSE
          |
          v
       SERVING
          |
          v
  Analyse décisionnelle
```

### Bases de données

- `retail_oltp` : système transactionnel.
- `retail_dw` : entrepôt de données.

### Schémas du Data Warehouse

| Schéma | Rôle |
|---|---|
| staging | Stockage des données sources |
| warehouse | Dimensions et table de faits |
| serving | Vues de restitution décisionnelle |

## 3. Technologies utilisées

- PostgreSQL 17
- Python 3
- Pandas
- SQLAlchemy
- Psycopg2
- Faker
- Docker et Docker Compose
- SQL
- pgAdmin 4
- Visual Studio Code
- Git et GitHub

## 4. Structure du projet

```text
retail-data-platform/
├── init/
│   └── 01-init.sql
├── data/
├── sql/
│   ├── 01-schema.sql
│   ├── 02-chargement.sql
│   ├── 03-analyses.sql
│   ├── 04-serving.sql
│   └── 05-validation.sql
├── generate.py
├── ingest.py
├── test_doublon.py
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## 5. Prérequis

Installer les outils suivants :

- Docker Desktop ou Docker Engine avec Compose.
- Python 3.
- pgAdmin 4 ou DBeaver Community.
- Git (facultatif).
- Visual Studio Code (facultatif).

## 6. Récupération du projet

### Option A — Cloner le dépôt GitHub

```bash
git clone https://github.com/oumaimaatmani/retail-data-platform.git
cd retail-data-platform
```

### Option B — Télécharger l'archive ZIP

1. Cliquer sur Code > Download ZIP.
2. Extraire l'intégralité de l'archive.
3. Ouvrir le dossier extrait dans VS Code.
4. Ouvrir un terminal à la racine du projet.

Toutes les commandes suivantes doivent être exécutées depuis le dossier contenant le fichier `docker-compose.yml`.

## 7. Installation et exécution

### Étape 1 — Démarrer PostgreSQL

Lancer Docker Desktop, puis exécuter :

```bash
docker compose up -d
```

Vérifier l'état du conteneur :

```bash
docker compose ps
```

Attendre que PostgreSQL soit opérationnel.

### Étape 2 — Créer l'environnement Python

```bash
python -m venv .venvDW
```

Activation sous Windows PowerShell :

```powershell
.\.venvDW\Scripts\Activate.ps1
```

Activation sous Linux ou macOS :

```bash
source .venvDW/bin/activate
```

### Étape 3 — Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

### Étape 4 — Générer les données sources

Vérifier que le dossier `data` existe et le créer si nécessaire.

```bash
python generate.py
```

Ce script génère les données synthétiques relatives aux commandes, lignes de commandes, clients, produits et magasins.

### Étape 5 — Se connecter à PostgreSQL

Utiliser les paramètres suivants :

| Paramètre | Valeur |
|---|---|
| SGBD | PostgreSQL |
| Nom de connexion | RetailMarket |
| Host | localhost |
| Port | 5432 |
| Username | admin |
| Password | admin123 |
| Database | retail_dw |

Ces identifiants sont destinés uniquement à l'environnement local du TP.

#### Avec pgAdmin 4

1. Ouvrir pgAdmin 4.
2. Cliquer sur Servers > Register > Server.
3. Renseigner les paramètres de connexion.
4. Sélectionner la base `retail_dw`.
5. Ouvrir le Query Tool.
6. Ouvrir les fichiers SQL à exécuter.

Raccourci :

- F5 : exécuter le script ou la requête sélectionnée.

#### Avec DBeaver Community

1. Ouvrir DBeaver.
2. Cliquer sur Database > New Database Connection.
3. Sélectionner PostgreSQL.
4. Renseigner les paramètres de connexion.
5. Cliquer sur Test Connection.
6. Télécharger le pilote PostgreSQL si nécessaire.
7. Cliquer sur Finish.
8. Sélectionner la connexion `retail_dw`.
9. Ouvrir SQL Editor > New SQL Script.

Raccourcis par défaut :

- Ctrl + Entrée : exécuter la requête courante.
- Alt + X : exécuter le script complet.

Le TP a été réalisé avec pgAdmin 4. Les scripts SQL peuvent également être exécutés avec DBeaver.

### Étape 6 — Créer le Data Warehouse

Exécuter le fichier suivant dans la base `retail_dw` :

```text
sql/01-schema.sql
```

Ce script crée les schémas et les structures du Data Warehouse.

### Étape 7 — Ingestion et contrôle qualité

Dans le terminal :

```bash
python ingest.py
```

Ce script charge les données dans le schéma `staging` et effectue les contrôles de qualité :

- Vérification des volumes.
- Détection des valeurs manquantes.
- Détection des doublons.
- Vérification de la cohérence des données.

#### Test des doublons (facultatif)

```bash
python test_doublon.py
```

Ce test permet de vérifier la détection et le rejet des doublons.

Vérifier que les données valides sont restaurées avant de poursuivre.

### Étape 8 — Charger le Data Warehouse

Exécuter :

```text
sql/02-chargement.sql
```

Ce script alimente les quatre dimensions et la table de faits.

> **Attention :** le script de chargement doit être exécuté une seule fois sur un entrepôt vide. Une deuxième exécution peut provoquer des erreurs de contraintes UNIQUE.

### Étape 9 — Exécuter les analyses SQL

Exécuter les requêtes du fichier :

```text
sql/03-analyses.sql
```

Les analyses comprennent :

- Chiffre d'affaires global.
- Chiffre d'affaires annuel et mensuel.
- Chiffre d'affaires par région.
- Chiffre d'affaires par catégorie.
- Top 10 des produits les plus vendus.
- Top 10 des clients par chiffre d'affaires.
- Marge par magasin.
- Panier moyen et taux de marge sur CA.
- Classement des magasins avec RANK().
- Agrégations OLAP avec ROLLUP.

### Étape 10 — Créer les vues de restitution

Exécuter :

```text
sql/04-serving.sql
```

Les six vues suivantes sont créées :

| Vue | Description |
|---|---|
| kpi_global | Indicateurs globaux |
| ventes_mensuelles | CA et marge par mois |
| ventes_par_region | CA par région |
| ventes_par_categorie | CA par catégorie |
| top_produits | Top 10 des produits |
| performance_magasins | Performance des magasins |

Exemple de consultation :

```sql
SELECT * FROM serving.kpi_global;
```

### Étape 11 — Validation finale

Exécuter :

```text
sql/05-validation.sql
```

Ce script vérifie les volumes, la cohérence financière et l'accessibilité des vues.

## 8. Modèle dimensionnel

Le Data Warehouse repose sur un schéma en étoile.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_VENTES : date_key
    DIM_CLIENT ||--o{ FACT_VENTES : client_key
    DIM_PRODUIT ||--o{ FACT_VENTES : produit_key
    DIM_MAGASIN ||--o{ FACT_VENTES : magasin_key

    DIM_DATE {
        integer date_key PK
        date date_complete
        integer annee
        integer trimestre
        integer mois
    }

    DIM_CLIENT {
        bigint client_key PK
        varchar client_id
        varchar nom
        varchar ville
        varchar segment
    }

    DIM_PRODUIT {
        bigint produit_key PK
        varchar produit_id
        varchar nom
        varchar categorie
        varchar sous_categorie
        varchar marque
    }

    DIM_MAGASIN {
        bigint magasin_key PK
        varchar magasin_id
        varchar nom
        varchar ville
        varchar region
    }

    FACT_VENTES {
        bigint vente_key PK
        bigint ligne_id
        bigint commande_id
        integer date_key FK
        bigint client_key FK
        bigint produit_key FK
        bigint magasin_key FK
        integer quantite
        numeric chiffre_affaires
        numeric cout_total
        numeric marge
    }
```

La granularité retenue est la ligne de commande.

Les principales mesures sont :

- Quantité vendue.
- Chiffre d'affaires.
- Coût total.
- Marge commerciale.

## 9. Résultats obtenus

### Volumes des données

| Table | Nombre de lignes |
|---|---:|
| staging.commandes | 20 000 |
| staging.lignes_commandes | 59 722 |
| staging.clients | 5 000 |
| staging.produits | 500 |
| staging.magasins | 20 |
| warehouse.dim_date | 730 |
| warehouse.dim_client | 5 000 |
| warehouse.dim_produit | 500 |
| warehouse.dim_magasin | 20 |
| warehouse.fact_ventes | 59 722 |

### Indicateurs décisionnels

| Indicateur | Résultat |
|---|---:|
| Chiffre d'affaires HT | 140 538 248,00 € |
| Coût total | 90 567 952,36 € |
| Marge totale | 49 970 295,64 € |
| Nombre de commandes | 20 000 |
| Quantité vendue | 179 043 |
| Panier moyen | 7 026,91 € |
| Taux de marge sur CA | 35,56 % |

Ces valeurs correspondent aux données générées lors de la réalisation du TP. Elles peuvent varier selon la génération des données.

## 10. Contrôles de validation

### Correspondance entre source et cible

```sql
SELECT
    (SELECT COUNT(*) FROM staging.lignes_commandes)
        AS source,
    (SELECT COUNT(*) FROM warehouse.fact_ventes)
        AS cible;
```

Les deux volumes doivent être identiques.

### Cohérence financière

```sql
SELECT COUNT(*) AS incoherences
FROM warehouse.fact_ventes
WHERE chiffre_affaires - cout_total <> marge;
```

Résultat attendu : 0.

### Vérification des vues

```sql
SELECT table_name
FROM information_schema.views
WHERE table_schema = 'serving';
```

Résultat attendu : six vues.

Tous les montants financiers sont exprimés en euros HT.

## 11. Récapitulatif des commandes

| Ordre | Commande ou fichier | Environnement |
|---|---|---|
| 1 | docker compose up -d | Terminal |
| 2 | docker compose ps | Terminal |
| 3 | python -m venv .venvDW | Terminal |
| 4 | Activation du venv | Terminal |
| 5 | pip install -r requirements.txt | Terminal |
| 6 | python generate.py | Terminal |
| 7 | sql/01-schema.sql | Client SQL |
| 8 | python ingest.py | Terminal |
| 9 | python test_doublon.py (facultatif) | Terminal |
| 10 | sql/02-chargement.sql | Client SQL |
| 11 | sql/03-analyses.sql | Client SQL |
| 12 | sql/04-serving.sql | Client SQL |
| 13 | sql/05-validation.sql | Client SQL |

## 12. Arrêt et redémarrage

Arrêter PostgreSQL sans supprimer les données :

```bash
docker compose stop
```

Redémarrer PostgreSQL :

```bash
docker compose up -d
```

Les données sont conservées dans le volume Docker.

Il n'est pas nécessaire de relancer les scripts de génération, d'ingestion et de chargement à chaque redémarrage.

> **Attention :** la commande `docker compose down -v` supprime les volumes Docker associés au projet et leurs données.

## 13. Conclusion

Ce projet met en œuvre une chaîne complète de Data Engineering, depuis la génération des données sources jusqu'à leur exploitation décisionnelle.

Le Data Warehouse obtenu permet de centraliser les données commerciales de RetailMarket, de contrôler leur qualité et de fournir des indicateurs réutilisables dans des outils de Business Intelligence.


