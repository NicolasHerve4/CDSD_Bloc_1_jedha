import requests
import pandas as pd

cities =["Mont Saint Michel",
"St Malo",
"Bayeux",
"Le Havre",
"Rouen",
"Paris",
"Amiens",
"Lille",
"Strasbourg",
"Chateau du Haut Koenigsbourg",
"Colmar",
"Eguisheim",
"Besancon",
"Dijon",
"Annecy",
"Grenoble",
"Lyon",
"La Palud-sur-Verdon", #Gorges du Verdon
"Bormes les Mimosas",
"Cassis",
"Marseille",
"Aix en Provence",
"Avignon",
"Uzes",
"Nimes",
"Aigues Mortes",
"Saintes Maries de la mer",
"Collioure",
"Carcassonne",
"Esplas-de-Sérou", #Ariege
"Toulouse",
"Montauban",
"Biarritz",
"Bayonne",
"La Rochelle"]


url      = "https://nominatim.openstreetmap.org/search"
headers  = {"User-Agent": "GeoCityLookup/1.0 (formation.herve4@gmail.com)"}

lat, lon = [], []

for i, ele in enumerate(cities):
    r = requests.get(
        url,
        params={
            "q": ele,            
            "countrycodes": "fr",
            "format": "json",
            "limit": 1
        },
        headers=headers
    )

    if r.status_code == 200: # Succes si get status 200
        data = r.json()
        lat.append(data[0]["lat"])
        lon.append(data[0]["lon"])

        print(f"✓ {i+1}/{len(cities)} - {ele}: OK")

    # message erreur si echec
    else:
        print(f"✗ {i+1}/{len(cities)} - {ele}: ERREUR {r.status_code}")

# Créer le DataFrame final avec une ligne par ville
df_coord = pd.DataFrame({
            "city": cities,
            "lat": lat,
            "lon": lon
            })

# Sauvegarder le dataframe dans un fichier csv

df_coord.to_csv('../data/cities_france_geocoded.csv', index=False)

