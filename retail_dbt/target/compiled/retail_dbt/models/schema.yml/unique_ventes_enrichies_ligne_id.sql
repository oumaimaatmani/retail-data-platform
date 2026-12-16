
    
    

select
    ligne_id as unique_field,
    count(*) as n_records

from "retail_dw"."dbt_retail"."ventes_enrichies"
where ligne_id is not null
group by ligne_id
having count(*) > 1


