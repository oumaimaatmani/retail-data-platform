-- 1. Vue des indicateurs globaux (KPI)
-- Centralisation des principaux indicateurs commerciaux.

CREATE OR REPLACE VIEW serving.kpi_global AS
SELECT
    SUM(chiffre_affaires) AS chiffre_affaires,
    SUM(cout_total) AS cout_total,
    SUM(marge) AS marge_totale,
    COUNT(DISTINCT commande_id) AS nombre_commandes,
    COUNT(DISTINCT client_key) AS nombre_clients,
    SUM(quantite) AS quantite_vendue,
    ROUND(
        SUM(chiffre_affaires)
        / NULLIF(COUNT(DISTINCT commande_id), 0),
        2
    ) AS panier_moyen
FROM warehouse.fact_ventes;


-- 2. Vue des ventes mensuelles
-- Analyse du chiffre d'affaires et de la marge par mois.

CREATE OR REPLACE VIEW serving.ventes_mensuelles AS
SELECT
    d.annee,
    d.mois,
    SUM(f.chiffre_affaires) AS chiffre_affaires,
    SUM(f.marge) AS marge
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d USING (date_key)
GROUP BY d.annee, d.mois;


-- 3. Vue des ventes par région
-- Analyse des performances commerciales par région.

CREATE OR REPLACE VIEW serving.ventes_par_region AS
SELECT
    m.region,
    SUM(f.chiffre_affaires) AS chiffre_affaires
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m USING (magasin_key)
GROUP BY m.region;


-- 4. Vue des ventes par catégorie
-- Analyse du chiffre d'affaires par catégorie de produits.

CREATE OR REPLACE VIEW serving.ventes_par_categorie AS
SELECT
    p.categorie,
    SUM(f.chiffre_affaires) AS chiffre_affaires
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p USING (produit_key)
GROUP BY p.categorie;


-- 5. Vue des dix produits les plus vendus
-- Classement des produits selon les quantités vendues.

CREATE OR REPLACE VIEW serving.top_produits AS
SELECT
    p.produit_id,
    p.nom,
    SUM(f.quantite) AS quantite
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p USING (produit_key)
GROUP BY p.produit_id, p.nom
ORDER BY quantite DESC, p.produit_id
LIMIT 10;


-- 6. Vue des performances des magasins
-- Comparaison du chiffre d'affaires et de la marge par magasin.

CREATE OR REPLACE VIEW serving.performance_magasins AS
SELECT
    m.magasin_id,
    m.nom,
    SUM(f.chiffre_affaires) AS chiffre_affaires,
    SUM(f.marge) AS marge
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m USING (magasin_key)
GROUP BY m.magasin_id, m.nom;


-- ============================================================
-- VERIFICATION DES VUES
-- ============================================================

-- Vérification des KPI globaux
SELECT * FROM serving.kpi_global;

-- Vérification des ventes mensuelles
SELECT * FROM serving.ventes_mensuelles
ORDER BY annee, mois;

-- Vérification des ventes par région
SELECT * FROM serving.ventes_par_region
ORDER BY chiffre_affaires DESC;

-- Vérification des ventes par catégorie
SELECT * FROM serving.ventes_par_categorie
ORDER BY chiffre_affaires DESC;

-- Vérification du Top 10 des produits
SELECT * FROM serving.top_produits
ORDER BY quantite DESC, produit_id;

-- Vérification des performances des magasins
SELECT * FROM serving.performance_magasins
ORDER BY chiffre_affaires DESC;

