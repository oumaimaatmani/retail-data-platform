-- 1. Chiffre d'affaires global
-- Calcul du montant total des ventes.
SELECT
    SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f;


-- 2. Chiffre d'affaires par année
-- Analyse de l'évolution annuelle des ventes.
SELECT
    d.annee,
    SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d USING (date_key)
GROUP BY d.annee
ORDER BY d.annee;


-- 3. Chiffre d'affaires par mois
-- Analyse de l'évolution mensuelle des ventes.
SELECT
    d.annee,
    d.mois,
    SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d USING (date_key)
GROUP BY d.annee, d.mois
ORDER BY d.annee, d.mois;


-- 4. Chiffre d'affaires par région
-- Comparaison des performances commerciales par région.
SELECT
    m.region,
    SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m USING (magasin_key)
GROUP BY m.region
ORDER BY m.region;


-- 5. Chiffre d'affaires par catégorie
-- Analyse de la contribution de chaque catégorie de produits.
SELECT
    p.categorie,
    SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p USING (produit_key)
GROUP BY p.categorie
ORDER BY p.categorie;


-- 6. Top 10 des produits les plus vendus
-- Classement des produits selon les quantités vendues.
SELECT
    p.produit_id,
    p.nom,
    SUM(f.quantite) AS quantite
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p USING (produit_key)
GROUP BY p.produit_id, p.nom
ORDER BY quantite DESC, p.produit_id
LIMIT 10;


-- 7. Top 10 des clients par chiffre d'affaires
-- Identification des clients générant le plus de revenus.
SELECT
    c.client_id,
    c.nom,
    SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f
JOIN warehouse.dim_client c USING (client_key)
GROUP BY c.client_id, c.nom
ORDER BY ca_eur DESC, c.client_id
LIMIT 10;


-- 8. Marge par magasin
-- Comparaison des marges commerciales des magasins.
SELECT
    m.magasin_id,
    m.nom,
    SUM(f.marge) AS marge
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m USING (magasin_key)
GROUP BY m.magasin_id, m.nom
ORDER BY marge DESC;


-- 9. Panier moyen et taux de marge sur CA
-- Panier moyen = CA total / Nombre de commandes distinctes.
-- Taux de marge sur CA = (Marge totale / CA total) * 100.
-- NULLIF permet d'éviter une division par zéro.
SELECT
    ROUND(
        SUM(f.chiffre_affaires)
        / NULLIF(COUNT(DISTINCT f.commande_id), 0),
        2
    ) AS panier_moyen,

    ROUND(
        100 * SUM(f.marge)
        / NULLIF(SUM(f.chiffre_affaires), 0),
        2
    ) AS taux_marge

FROM warehouse.fact_ventes f;


-- 10. Classement des magasins par chiffre d'affaires
-- Utilisation de RANK() pour attribuer un rang à chaque magasin.
SELECT
    m.magasin_id,
    m.nom,
    SUM(f.chiffre_affaires) AS ca_eur,
    RANK() OVER (
        ORDER BY SUM(f.chiffre_affaires) DESC
    ) AS rang
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m USING (magasin_key)
GROUP BY m.magasin_id, m.nom
ORDER BY rang, m.magasin_id;


-- ============================================================
-- 7.2 - INTRODUCTION A OLAP
-- ============================================================


-- 11. Agrégation hiérarchique du chiffre d'affaires
-- ROLLUP calcule les agrégations mensuelles, trimestrielles,
-- annuelles et le total global.
--
-- GROUPING permet d'identifier le niveau d'agrégation :
-- 0 : Chiffre d'affaires mensuel
-- 1 : Sous-total trimestriel
-- 3 : Sous-total annuel
-- 7 : Total global

SELECT
    d.annee,
    d.trimestre,
    d.mois,
    SUM(f.chiffre_affaires) AS ca,
    GROUPING(
        d.annee,
        d.trimestre,
        d.mois
    ) AS niveau
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d USING (date_key)
GROUP BY ROLLUP (
    d.annee,
    d.trimestre,
    d.mois
)
ORDER BY d.annee, d.trimestre, d.mois;

SELECT * FROM serving.kpi_global;