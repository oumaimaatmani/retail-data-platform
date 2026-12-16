
  create view "retail_dw"."dbt_retail"."stg_produits__dbt_tmp"
    
    
  as (
    

SELECT
    produit_id,
    TRIM(nom) AS nom,
    categorie,
    marque
FROM "retail_dw"."staging"."produits"
  );