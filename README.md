# 🌍 Projet Kayak - Planificateur de Voyages en France

## 📋 Description du Projet

Ce projet vise à aider les utilisateurs à planifier leurs voyages en France en combinant des données météorologiques et des informations sur les hôtels. L'objectif est d'identifier les meilleures destinations françaises en fonction de critères météo et de qualité d'hébergement.

Le projet s'appuie sur les **35 meilleures villes à visiter en France** selon One Week In.com et collecte des données en temps réel via différentes API et techniques de web scraping.

---

## 🎯 Objectifs

1. **Collecter les données géographiques** des 35 villes françaises les plus populaires
2. **Récupérer les prévisions météorologiques** sur 7 jours pour chaque ville
3. **Extraire les informations sur les hôtels** disponibles via web scraping (Booking.com)
4. **Fusionner et analyser les données** pour identifier les meilleures destinations
5. **Visualiser les résultats** sur des cartes interactives
6. **Stocker les données** dans AWS S3 et AWS RDS

---

## 📊 Gestions des  Données

### 1. Collecte des Coordonnées GPS 📍
**Script** : `coordonnee/coord_gps.py`

- Liste des 35 villes françaises
- Appel à l'API Nominatim pour obtenir latitude/longitude
- Gestion des cas spéciaux (Gorges du Verdon → La Palud-sur-Verdon, Ariège → Esplas-de-Sérou)
- **Output** : `data/cities_france_geocoded.csv`

### 2. Récupération des Données Météo ☀️
**Script** : `meteo/meteo.py`

- Appel à l'API OpenWeatherMap pour chaque ville
- Prévisions sur 7 jours
- Calcul des moyennes : température, humidité, vent, précipitations, UV
- **Output** : `data/cities_france_weather.csv`

### 3. Web Scraping des Hôtels 🏨
**Scripts** :
- `booking/scrapping_url.py` : extraction des URLs d'hôtels
- `booking/scrapping_book_detail.py` : extraction des détails (nom, note, prix, coordonnées...)

**Output** :
- `data/hotels_france_booking.csv`
- `data/hotels_details.csv`
- `data/hotels_france_complete.csv`

### 4. Fusion des Données 🔗
**Notebook** : `Merge/Merge_data.ipynb`

- Fusion des données météo et hôtels par ville
- Nettoyage et enrichissement
- Calcul d'indicateurs composites
- **Output** : `data/all_data.csv`

### 5. Stockage Cloud ☁️
**Script** : `boto/boto.py`

- Upload du fichier final vers **AWS S3**
- Import dans une base de données **AWS RDS (PostgreSQL)**
- **Preuve** : captures d'écran dans `S3_RDS_image/`

---

## 📈 Analyses et Visualisations

### Graphiques Disponibles

1. **Carte des meilleures destinations selon la météo**
   - Visualisation sur carte de France
   - Points colorés selon la température moyenne sur 7 jours
   - Top 5 des villes par météo

2. **Carte des meilleurs hôtels**
   - Visualisation par ville (ex: Collioure)
   - Taille des points proportionnelle aux notes
   - Informations au survol (nom, note, ville)

3. **Analyses statistiques**
   - Corrélation météo / disponibilité hôtelière
   - Distribution des prix par région
   - Tendances météorologiques par ville

---

## 🛠️ Installation et Utilisation
```
compte AWS (S3 + RDS)
clé API OpenWeatherMap
```

### Installation des dépendances

```bash
pip install pandas requests selenium beautifulsoup4 plotly matplotlib boto3 python-dotenv
```

### Configuration

1. Créer un fichier `.env` à la racine du projet   


## 🎨 Exemples de Visualisations

### Top 5 des destinations avec la meilleure météo
![Carte météo](S3_RDS_image/carte_meteo_exemple.png)

### Meilleurs hôtels à Collioure
![Carte hôtels](S3_RDS_image/carte_hotels_exemple.png)

---

## ⚠️ Limitations et Améliorations Futures

### Limitations Actuelles
- Scraping Booking.com peut être bloqué (rate limiting, CAPTCHA)
- Données météo limitées à 7 jours de prévisions
- Plage de notes hôtelières parfois très resserrée (9.1-9.3)
- Absence de données sur les activités touristiques


## 👤 Auteur

**Nicolas Hervé**
- Formation Jedha - Certification Data Science


