
  create view "retail_dw"."dbt_retail"."stg_clients__dbt_tmp"
    
    
  as (
    

SELECT
    client_id,
    TRIM(nom) AS nom,
    ville,
    segment
FROM "retail_dw"."staging"."clients"
  );