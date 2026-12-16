
  create view "retail_dw"."dbt_retail"."ventes_par_produit__dbt_tmp"
    
    
  as (
    

SELECT
    produit_id,
    produit,
    SUM(quantite) AS quantite_vendue,
    SUM(chiffre_affaires) AS ca_total
FROM "retail_dw"."dbt_retail"."ventes_enrichies"
GROUP BY produit_id, produit
  );