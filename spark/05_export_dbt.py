
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://admin:admin123@localhost:5432/retail_dw"
)

path = Path("datalake/comparaison")
path.mkdir(parents=True, exist_ok=True)

for nom in ["ventes_par_categorie", "ventes_par_produit"]:
    df = pd.read_sql(
        f"SELECT * FROM dbt_retail.{nom}", engine
    )

    df.to_csv(path / f"{nom}.csv", index=False)

    print(nom, ":", len(df), "lignes")

print("Export dbt termine")
