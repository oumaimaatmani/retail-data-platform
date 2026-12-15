
import pandas as pd
from sqlalchemy import create_engine

# 1. Connexion à la base source
engine = create_engine(
    "postgresql+psycopg2://admin:admin123@localhost:5432/retail_oltp"
)

# 2. Acquisition des cinq sources
sources = {
    "commandes": pd.read_sql("SELECT * FROM commandes", engine),
    "lignes_commandes": pd.read_sql("SELECT * FROM lignes_commandes", engine),
    "clients": pd.read_json("data/clients.json"),
    "produits": pd.read_csv("data/produits.csv"),
    "magasins": pd.read_csv("data/magasins.csv")
}

# 3. Clés métier de chaque source
cles = {
    "commandes": "commande_id",
    "lignes_commandes": "ligne_id",
    "clients": "client_id",
    "produits": "produit_id",
    "magasins": "magasin_id"
}

print("\n========== 1. STRUCTURE ET TYPES ==========")

for nom, df in sources.items():
    print(f"\n--- {nom.upper()} ---")
    print("Nombre de lignes :", len(df))
    print("Colonnes :", list(df.columns))
    print("\nTypes :")
    print(df.dtypes)

    print("\nValeurs manquantes :")
    print(df.isna().sum())

    print("\nDoublons de lignes :", df.duplicated().sum())

    cle = cles[nom]
    print(f"Doublons sur {cle} :", df[cle].duplicated().sum())
    print(f"Clé {cle} sans valeur :", df[cle].isna().sum())

print("\n========== 2. VERIFICATION DES RELATIONS ==========")

commandes = sources["commandes"]
lignes = sources["lignes_commandes"]

relations = {
    "Commande -> Client": commandes["client_id"].isin(
        sources["clients"]["client_id"]
    ).all(),

    "Commande -> Magasin": commandes["magasin_id"].isin(
        sources["magasins"]["magasin_id"]
    ).all(),

    "Ligne -> Commande": lignes["commande_id"].isin(
        commandes["commande_id"]
    ).all(),

    "Ligne -> Produit": lignes["produit_id"].isin(
        sources["produits"]["produit_id"]
    ).all()
}

for relation, valide in relations.items():
    print(relation, ":", "OK" if valide else "ERREUR")

print("\n========== 3. CONTROLES METIER ==========")

print(
    "Quantités positives :",
    (lignes["quantite"] > 0).all()
)

print(
    "Prix et coûts positifs ou nuls :",
    (lignes[["prix_unitaire", "cout_unitaire"]] >= 0).all().all()
)

print("\nAnalyse terminée.")
