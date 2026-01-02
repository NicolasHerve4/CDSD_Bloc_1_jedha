# Projet Kayak - Planificateur de Voyages en France

## Description du Projet

Ce projet vise à aider les utilisateurs à planifier leurs voyages en France en combinant des données météorologiques et des informations sur les hôtels. L'objectif est d'identifier les meilleures destinations françaises en fonction de critères météo et de qualité d'hébergement.

Le projet s'appuie sur les **35 meilleures villes à visiter en France** selon One Week In.com et collecte des données en temps réel via différentes API et techniques de web scraping.

---

## 🎯 Objectifs

- Collecter les données géographiques : des 35 villes françaises les plus populaires
- Récupérer les prévisions météorologiques : sur 7 jours pour chaque ville
- Extraire les informations sur les hôtels : disponibles via web scraping (Booking.com)
- Fusionner et analyser les données : pour identifier les meilleures destinations
- Stocker les données : dans AWS S3 et Neon DB
- Visualiser les résultats : sur des cartes interactives


---

## Gestions du projet

### Collecte des Coordonnées GPS
`coordonnee/coord_gps.py`

- Liste des 35 villes françaises
- Appel à l'API Nominatim pour obtenir latitude/longitude
- Gestion des cas spéciaux (Gorges du Verdon → La Palud-sur-Verdon, Ariège → Esplas-de-Sérou)
**CSV** : `data/cities_france_geocoded.csv`

### 2. Récupération des Données Météo
`meteo/meteo.py`

- Appel à l'API OpenWeatherMap pour chaque ville
- Prévisions sur 7 jours
- Calcul des moyennes : température, humidité, vent, précipitations, UV
**CSV** : `data/cities_france_weather.csv`

### 3. Web Scraping des Hôtels

- `booking/scrapping_url.py` : extraction des URLs d'hôtels
- `booking/scrapping_book_detail.py` : extraction des détails (nom, note, prix, coordonnées, commentaires...)

**CSV** :
- `data/hotels_france_booking.csv`
- `data/hotels_details.csv`
- `data/hotels_france_complete.csv`

### 4. Fusion des Données
`Merge/Merge_data.ipynb`

- Fusion des données météo et hôtels par ville
**csv** : `data/all_data.csv`

### 5. Stockage Cloud
**Script** : `boto/boto.py`

- Upload du fichier final vers **AWS S3**
- Import dans une base de données **NeonDB (PostgreSQL)**
- Requetes SQL avec **SQLaclhemy**
- captures d'écran dans `NeondB screenshot, carte meteo et hotel Bayonne`

---



## 🛠️ Installation et Utilisation
```
compte AWS (S3 + NeonDB)
clé API OpenWeatherMap
```

### Installation des dépendances

```bash
pip install pandas requests beautifulsoup4 plotly matplotlib boto3 python-dotenv
```

## 👤 Auteur

**Nicolas Hervé**
- Formation Jedha - Certification Data Science


