

SELECT
    client_id,
    TRIM(nom) AS nom,
    ville,
    segment
FROM "retail_dw"."staging"."clients"