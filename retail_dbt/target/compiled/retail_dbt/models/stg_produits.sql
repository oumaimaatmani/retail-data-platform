

SELECT
    produit_id,
    TRIM(nom) AS nom,
    categorie,
    marque
FROM "retail_dw"."staging"."produits"