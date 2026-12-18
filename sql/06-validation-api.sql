SELECT
    categorie,
    chiffre_affaires AS ca_total
FROM serving.ventes_par_categorie
WHERE categorie = 'Informatique'
ORDER BY ca_total DESC;

SELECT
    p.magasin_id,
    p.nom,
    m.ville,
    p.chiffre_affaires AS ca_total,
    p.marge
FROM serving.performance_magasins p
JOIN warehouse.dim_magasin m
    ON p.magasin_id = m.magasin_id
WHERE m.ville = 'Paris'
ORDER BY ca_total DESC;

SELECT
    produit_id,
    nom,
    quantite AS quantite_vendue
FROM serving.top_produits
ORDER BY quantite_vendue DESC, produit_id
LIMIT 3;

SELECT *
FROM serving.kpi_global;