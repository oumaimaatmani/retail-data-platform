
  
    

  create  table "retail_dw"."dbt_retail"."ventes_enrichies__dbt_tmp"
  
  
    as
  
  (
    

SELECT
    l.ligne_id,
    l.commande_id,
    l.produit_id,
    p.nom AS produit,
    p.categorie,
    l.quantite,
    l.quantite * l.prix_unitaire AS chiffre_affaires,
    l.quantite * l.cout_unitaire AS cout_total,
    l.quantite * (l.prix_unitaire - l.cout_unitaire) AS marge
FROM "retail_dw"."staging"."lignes_commandes" l
JOIN "retail_dw"."dbt_retail"."stg_produits" p
    ON l.produit_id = p.produit_id
  );
  