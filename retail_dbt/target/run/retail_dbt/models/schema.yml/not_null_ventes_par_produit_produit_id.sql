
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select produit_id
from "retail_dw"."dbt_retail"."ventes_par_produit"
where produit_id is null



  
  
      
    ) dbt_internal_test