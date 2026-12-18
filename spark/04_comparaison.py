
from pathlib import Path
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Retail Comparaison") \
    .master("local[2]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

sources = [
    "produits",
    "clients",
    "magasins",
    "commandes",
    "lignes_commandes"
]

volumes = []
tailles = []

for nom in sources:

    extension = "json" if nom == "clients" else "csv"

    bronze = Path(f"datalake/bronze/{nom}.{extension}")
    silver = Path(f"datalake/silver/{nom}")

    # Lecture Bronze
    if nom == "clients":
        df_bronze = spark.read.json(
            str(bronze), multiLine=True
        )
    else:
        df_bronze = spark.read.csv(
            str(bronze), header=True
        )

    # Lecture Silver
    df_silver = spark.read.parquet(str(silver))

    nb_bronze = df_bronze.count()
    nb_silver = df_silver.count()

    volumes.append((
        nom,
        nb_bronze,
        nb_silver,
        nb_bronze - nb_silver
    ))

    # Comparaison des tailles en octets
    taille_bronze = bronze.stat().st_size

    taille_silver = sum(
        f.stat().st_size
        for f in silver.rglob("*.parquet")
    )

    reduction = round(
        (1 - taille_silver / taille_bronze) * 100,
        2
    )

    tailles.append((
        nom,
        taille_bronze,
        taille_silver,
        reduction
    ))

print("\n=== COMPARAISON DES VOLUMES ===")

spark.createDataFrame(
    volumes,
    ["source", "bronze", "silver", "ecart"]
).show(truncate=False)

print("\n=== COMPARAISON DES TAILLES EN OCTETS ===")

spark.createDataFrame(
    tailles,
    ["source", "taille_brute", "taille_parquet", "reduction_pct"]
).show(truncate=False)

spark.stop()
