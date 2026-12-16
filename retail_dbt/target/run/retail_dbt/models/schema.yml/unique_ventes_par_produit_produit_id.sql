
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

select
    produit_id as unique_field,
    count(*) as n_records

from "retail_dw"."dbt_retail"."ventes_par_produit"
where produit_id is not null
group by produit_id
having count(*) > 1



  
  
      
    ) dbt_internal_test