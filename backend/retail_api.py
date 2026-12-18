from flask import Flask, jsonify, request, render_template
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import os


# ==========================================
# 1. INITIALISATION DE L'APPLICATION
# ==========================================

app = Flask(__name__)

engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_pre_ping=True
)


# ==========================================
# 2. EXECUTION DES REQUETES SQL
# ==========================================

def query(sql, params=None):

    with engine.connect() as conn:

        resultat = conn.execute(
            text(sql),
            params or {}
        )

        return [
            dict(row)
            for row in resultat.mappings()
        ]


# ==========================================
# 3. ROUTE D'ACCUEIL
# ==========================================

@app.get("/")
def accueil():

    return jsonify({
        "application": "Retail Analytics API"
    })


# ==========================================
# 4. INDICATEURS GLOBAUX
# ==========================================

@app.get("/api/kpi")
def kpi():
    region = request.args.get("region", "").strip()

    if not region:
        return jsonify(
            query("SELECT * FROM serving.kpi_global")[0]
        )

    sql = """
        SELECT
            SUM(f.chiffre_affaires) AS chiffre_affaires,
            SUM(f.cout_total) AS cout_total,
            SUM(f.marge) AS marge_totale,
            COUNT(DISTINCT f.commande_id) AS nombre_commandes,
            COUNT(DISTINCT f.client_key) AS nombre_clients,
            SUM(f.quantite) AS quantite_vendue,
            ROUND(
                SUM(f.chiffre_affaires)
                / NULLIF(COUNT(DISTINCT f.commande_id), 0),
                2
            ) AS panier_moyen
        FROM warehouse.fact_ventes f
        JOIN warehouse.dim_magasin m USING (magasin_key)
        WHERE m.region = :region
    """

    return jsonify(query(sql, {"region": region})[0])


# ==========================================
# 5. VENTES PAR REGION
# ==========================================

@app.get("/api/ventes/regions")
def regions():

    region = request.args.get("region")

    sql = """
        SELECT
            region,
            chiffre_affaires AS ca_total
        FROM serving.ventes_par_region
    """

    params = {}

    if region:
        sql += " WHERE region = :region"
        params["region"] = region

    sql += " ORDER BY ca_total DESC"

    return jsonify(query(sql, params))


# ==========================================
# 6. VENTES PAR CATEGORIE
# ==========================================

@app.get("/api/ventes/categories")
def categories():

    categorie = request.args.get("categorie")

    sql = """
        SELECT
            categorie,
            chiffre_affaires AS ca_total
        FROM serving.ventes_par_categorie
    """

    params = {}

    if categorie:
        sql += " WHERE categorie = :categorie"
        params["categorie"] = categorie

    sql += " ORDER BY ca_total DESC"

    return jsonify(query(sql, params))


# ==========================================
# 7. TOP PRODUITS
# ==========================================

@app.get("/api/produits/top")
def top_produits():

    valeur = request.args.get("limit", "10")

    try:
        limite = int(valeur)

    except ValueError:
        return jsonify({
            "error": "La limite doit etre un entier"
        }), 400

    if not 1 <= limite <= 10:
        return jsonify({
            "error": "La limite doit etre comprise entre 1 et 10"
        }), 400

    sql = """
        SELECT
            produit_id,
            nom,
            quantite AS quantite_vendue
        FROM serving.top_produits
        ORDER BY quantite_vendue DESC, produit_id
        LIMIT :limite
    """

    return jsonify(
        query(sql, {"limite": limite})
    )


# ==========================================
# 8. PERFORMANCE DES MAGASINS
# ==========================================

@app.get("/api/magasins/performance")
def performance_magasins():

    ville = request.args.get("ville")

    sql = """
        SELECT
            p.magasin_id,
            p.nom,
            m.ville,
            p.chiffre_affaires AS ca_total,
            p.marge
        FROM serving.performance_magasins p
        JOIN warehouse.dim_magasin m
            ON p.magasin_id = m.magasin_id
    """

    params = {}

    if ville:
        sql += " WHERE m.ville = :ville"
        params["ville"] = ville

    sql += " ORDER BY ca_total DESC"

    return jsonify(query(sql, params))


# ==========================================
# 9. VERIFICATION DE LA CONNEXION
# ==========================================

@app.get("/api/health")
def health():

    try:
        query("SELECT 1")

        return jsonify({
            "status": "OK"
        }), 200

    except SQLAlchemyError:

        return jsonify({
            "status": "ERROR"
        }), 503


# ==========================================
# 10. DASHBOARD WEB
# ==========================================

@app.get("/dashboard")
def dashboard():
    return render_template("dashboard.html")

# ==========================================
# 11. DEMARRAGE DU SERVEUR
# ==========================================
if __name__ == "__main__":

    print("\n==============================================")
    print(" RETAIL ANALYTICS - DASHBOARD")
    print(" Dashboard : http://127.0.0.1:5000/dashboard")
    print(" API REST  : http://127.0.0.1:5000/")
    print(" Health    : http://127.0.0.1:5000/api/health")
    print("==============================================\n", flush=True)

    app.run(port=5000)