
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder \
    .appName("Retail Gold") \
    .master("local[2]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Lecture des donnees Silver
p = spark.read.parquet("datalake/silver/produits")
l = spark.read.parquet("datalake/silver/lignes_commandes")

# Jointure entre les ventes et les produits
v = l.join(
    p.select("produit_id", "nom", "categorie"),
    "produit_id",
    "inner"
)

# Calcul du chiffre d'affaires
v = v.withColumn(
    "chiffre_affaires",
    F.col("quantite") * F.col("prix_unitaire")
)

# Calcul de la marge
v = v.withColumn(
    "marge",
    F.col("quantite") *
    (F.col("prix_unitaire") - F.col("cout_unitaire"))
)

# Agregation par categorie
r = v.groupBy("categorie").agg(
    F.sum("quantite").alias("quantite_vendue"),
    F.sum("chiffre_affaires").alias("ca_total"),
    F.sum("marge").alias("marge_totale")
)

# Stockage dans la couche Gold
r.write.mode("overwrite").parquet(
    "datalake/gold/ventes_par_categorie"
)

# Consultation avec Spark SQL
r.createOrReplaceTempView("ventes")

spark.sql("""
    SELECT *
    FROM ventes
    ORDER BY ca_total DESC
""").show(truncate=False)


# Agregation par produit
produits = v.groupBy("produit_id", "nom").agg(
    F.sum("quantite").alias("quantite_vendue"),
    F.sum("chiffre_affaires").alias("ca_total"),
    F.sum("marge").alias("marge_totale")
)

# Stockage Gold
produits.write.mode("overwrite").parquet(
    "datalake/gold/ventes_par_produit"
)

print("\n=== VENTES PAR PRODUIT ===")
print("Nombre de produits :", produits.count())

produits.orderBy("produit_id").show(
    20, truncate=False
)

# Top 10 des produits par chiffre d'affaires
print("\n=== TOP 10 PRODUITS PAR CA ===")

produits.orderBy(
    F.desc("ca_total"), "produit_id"
).show(10, truncate=False)


# Lecture des commandes et magasins Silver
c = spark.read.parquet("datalake/silver/commandes")
m = spark.read.parquet("datalake/silver/magasins")

# Jointures et agregation par magasin
magasins = v.join(
    c.select("commande_id", "magasin_id"),
    "commande_id",
    "inner"
).join(
    m.select(
        "magasin_id",
        F.col("nom").alias("magasin")
    ),
    "magasin_id",
    "inner"
).groupBy("magasin_id", "magasin").agg(
    F.sum("quantite").alias("quantite_vendue"),
    F.sum("chiffre_affaires").alias("ca_total"),
    F.sum("marge").alias("marge_totale")
)

# Stockage Gold
magasins.write.mode("overwrite").parquet(
    "datalake/gold/ventes_par_magasin"
)

print("\n=== VENTES PAR MAGASIN ===")
print("Nombre de magasins :", magasins.count())

magasins.orderBy(
    F.desc("ca_total")
).show(20, truncate=False)


spark.stop()
