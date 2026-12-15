import pandas as pd

# Acquisition des données clients
clients = pd.read_json("data/clients.json")

# Création d'une copie avec un doublon
clients_test = pd.concat(
    [clients.copy(), clients.iloc[[0]]],
    ignore_index=True
)

print("Nombre de clients initial :", len(clients))
print("Nombre de clients après ajout :", len(clients_test))
print("Nombre de doublons :", clients_test.duplicated().sum())

# Test du contrôle qualité
try:
    assert clients_test["client_id"].is_unique, \
        "Doublon détecté sur client_id"

except AssertionError as e:
    print("Contrôle qualité : ECHEC")
    print(e)

# Retour aux données valides
clients_test = clients.copy()

assert clients_test["client_id"].is_unique
print("Contrôle après restauration : OK")