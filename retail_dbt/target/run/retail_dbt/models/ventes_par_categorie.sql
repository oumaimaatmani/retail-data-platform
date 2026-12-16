
  create view "retail_dw"."dbt_retail"."ventes_par_categorie__dbt_tmp"
    
    
  as (
    

SELECT
    categorie,
    SUM(quantite) AS quantite_vendue,
    SUM(chiffre_affaires) AS ca_total,
    SUM(marge) AS marge_totale
FROM "retail_dw"."dbt_retail"."ventes_enrichies"
GROUP BY categorie
  );