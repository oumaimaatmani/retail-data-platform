
    
    

select
    produit_id as unique_field,
    count(*) as n_records

from "retail_dw"."dbt_retail"."ventes_par_produit"
where produit_id is not null
group by produit_id
having count(*) > 1


