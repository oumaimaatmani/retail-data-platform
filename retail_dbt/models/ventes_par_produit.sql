{{ config(materialized='view') }}

SELECT
    produit_id,
    produit,
    SUM(quantite) AS quantite_vendue,
    SUM(chiffre_affaires) AS ca_total
FROM {{ ref('ventes_enrichies') }}
GROUP BY produit_id, produit