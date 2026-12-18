
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder \
    .appName("Comparaison Spark dbt") \
    .master("local[2]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

for nom, cle in [
    ("ventes_par_categorie", "categorie"),
    ("ventes_par_produit", "produit_id")
]:

    gold = spark.read.parquet(
        f"datalake/gold/{nom}"
    )

    dbt = spark.read.csv(
        f"datalake/comparaison/{nom}.csv",
        header=True,
        inferSchema=True
    )

    g = gold.alias("g")
    d = dbt.alias("d")

    # Comparaison des indicateurs communs
    colonnes = [
        F.col(cle),

        F.col("g.ca_total")
        .cast("decimal(18,2)").alias("ca_spark"),

        F.col("d.ca_total")
        .cast("decimal(18,2)").alias("ca_dbt"),

        (
            F.col("g.ca_total").cast("decimal(18,2)") -
            F.col("d.ca_total").cast("decimal(18,2)")
        ).alias("ecart_ca"),

        (
            F.col("g.quantite_vendue") -
            F.col("d.quantite_vendue")
        ).alias("ecart_quantite")
    ]

    indicateurs = ["ecart_ca", "ecart_quantite"]

    # Comparer la marge uniquement si elle existe
    # dans les deux modeles
    if "marge_totale" in gold.columns and \
       "marge_totale" in dbt.columns:

        colonnes.append(
            (
                F.col("g.marge_totale").cast("decimal(18,2)") -
                F.col("d.marge_totale").cast("decimal(18,2)")
            ).alias("ecart_marge")
        )

        indicateurs.append("ecart_marge")

    comparaison = g.join(
        d, cle, "full_outer"
    ).select(*colonnes)

    # Detection des anomalies
    condition = F.lit(False)

    for indicateur in indicateurs:
        condition = condition | (
            F.col(indicateur).isNull() |
            (F.col(indicateur) != 0)
        )

    anomalies = comparaison.filter(condition)

    print(f"\n=== COMPARAISON {nom.upper()} ===")

    comparaison.orderBy(cle).show(
        10, truncate=False
    )

    print("Nombre de lignes :", comparaison.count())
    print("Nombre d'anomalies :", anomalies.count())

    if "ecart_marge" not in indicateurs:
        print("Marge non comparee : absente du modele dbt")

spark.stop()
