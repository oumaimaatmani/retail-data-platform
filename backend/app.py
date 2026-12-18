from flask import Flask, jsonify, request
from math import isfinite

# Initialisation de l'application Flask
app = Flask(__name__)

# Données stockées temporairement en mémoire
produits = [
    {"id": 1, "nom": "Ordinateur", "prix": 800},
    {"id": 2, "nom": "Smartphone", "prix": 500}
]
# Données des magasins
magasins = [
    {
        "id": 1,
        "nom": "Retail Paris",
        "ville": "Paris"
    },
    {
        "id": 2,
        "nom": "Retail Lyon",
        "ville": "Lyon"
    }
]

# Validation du prix
def prix_valide(prix):

    return (
        isinstance(prix, (int, float))
        and not isinstance(prix, bool)
        and (isinstance(prix, int) or isfinite(prix))
        and prix > 0
    )

# Route d'accueil
@app.get("/")
def accueil():
    return jsonify({"message": "Retail API"})


# Récupérer tous les produits
@app.get("/api/produits")
def liste():
    return jsonify(produits)


# Récupérer un produit par son identifiant
@app.get("/api/produits/<int:id>")
def detail(id):

    produit = next(
        (p for p in produits if p["id"] == id),
        None
    )

    if produit is None:
        return jsonify({
            "error": "Produit introuvable"
        }), 404

    return jsonify(produit)


# Ajouter un nouveau produit
@app.post("/api/produits")
def ajouter():

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not {"nom", "prix"} <= data.keys():
        return jsonify({
            "error": "Nom et prix obligatoires"
        }), 400

    if not prix_valide(data["prix"]):
        return jsonify({
            "error": "Le prix doit etre strictement positif"
        }), 400 
    
    produit = {
        "id": max(
            (p["id"] for p in produits),
            default=0
        ) + 1,
        "nom": data["nom"],
        "prix": data["prix"]
    }

    produits.append(produit)

    return jsonify(produit), 201

# Modifier un produit existant
@app.put("/api/produits/<int:id>")
def modifier(id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not {"nom", "prix"} <= data.keys():
        return jsonify({
            "error": "Nom et prix obligatoires"
        }), 400

    if not prix_valide(data["prix"]):
        return jsonify({
            "error": "Le prix doit etre strictement positif"
        }), 400
    
    for produit in produits:
        if produit["id"] == id:

            produit.update(
                nom=data["nom"],
                prix=data["prix"]
            )

            return jsonify(produit), 200

    return jsonify({
        "error": "Produit introuvable"
    }), 404


# Supprimer un produit existant
@app.delete("/api/produits/<int:id>")
def supprimer(id):

    for produit in produits:
        if produit["id"] == id:

            produits.remove(produit)

            return "", 204

    return jsonify({
        "error": "Produit introuvable"
    }), 404

# ==========================================
# GESTION DES MAGASINS
# ==========================================

# GET : récupérer tous les magasins
@app.get("/api/magasins")
def liste_magasins():
    return jsonify(magasins), 200


# GET : récupérer un magasin par son ID
@app.get("/api/magasins/<int:id>")
def detail_magasin(id):

    magasin = next(
        (m for m in magasins if m["id"] == id),
        None
    )

    if magasin is None:
        return jsonify({
            "error": "Magasin introuvable"
        }), 404

    return jsonify(magasin), 200


# Validation des données d'un magasin
def magasin_valide(data):

    return (
        isinstance(data, dict)
        and isinstance(data.get("nom"), str)
        and bool(data["nom"].strip())
        and isinstance(data.get("ville"), str)
        and bool(data["ville"].strip())
    )


# POST : ajouter un magasin
@app.post("/api/magasins")
def ajouter_magasin():

    data = request.get_json(silent=True)

    if not magasin_valide(data):
        return jsonify({
            "error": "Nom et ville obligatoires"
        }), 400

    magasin = {
        "id": max(
            (m["id"] for m in magasins),
            default=0
        ) + 1,
        "nom": data["nom"].strip(),
        "ville": data["ville"].strip()
    }

    magasins.append(magasin)

    return jsonify(magasin), 201


# PUT : modifier un magasin
@app.put("/api/magasins/<int:id>")
def modifier_magasin(id):

    data = request.get_json(silent=True)

    if not magasin_valide(data):
        return jsonify({
            "error": "Nom et ville obligatoires"
        }), 400

    for magasin in magasins:
        if magasin["id"] == id:

            magasin.update(
                nom=data["nom"].strip(),
                ville=data["ville"].strip()
            )

            return jsonify(magasin), 200

    return jsonify({
        "error": "Magasin introuvable"
    }), 404


# DELETE : supprimer un magasin
@app.delete("/api/magasins/<int:id>")
def supprimer_magasin(id):

    for magasin in magasins:
        if magasin["id"] == id:

            magasins.remove(magasin)

            return "", 204

    return jsonify({
        "error": "Magasin introuvable"
    }), 404

# Démarrage du serveur Flask
if __name__ == "__main__":
    app.run(port=5000)