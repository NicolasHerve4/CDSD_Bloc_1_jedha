import boto3
import pandas as pd
import plotly.express as px
import os
import dotenv
#rappel sql achemy cours (on le fait sans pgadmin)
from sqlalchemy import create_engine 
from sqlalchemy.sql import text 

dotenv.load_dotenv()

# connexion au service S3 d'AWS
session = boto3.Session(
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

# création du bucket dans S3
try:
    s3 = session.resource("s3")
    bucket = s3.create_bucket(Bucket="bucket-from-kayak-project",
        CreateBucketConfiguration={'LocationConstraint': 'eu-west-3'}) #localisation Paris
    print("✓ Bucket S3 créé avec succès")
except Exception as e:
    s3 = session.resource("s3")
    bucket = s3.Bucket("bucket-from-kayak-project")
    print("connecté avec succès au bucket S3 existant")

# upload du fichier csv dans le bucket
bucket.upload_file(Filename="../data/all_data.csv", Key="all_data.csv")
print("✓ Fichier uploadé dans le bucket S3")
# Charger les données depuis le CSV
df = pd.read_csv('../data/all_data.csv')
print("les données sont chargées dans df avec succès.")

# Créer la connexion à Neon DB PostgreSQL (remplace RDS)
neon_url = os.getenv('NEON_DB_URL')

try:
    # Créer l'engine SQLAlchemy pour Neon DB
    engine = create_engine(neon_url, echo=True)

    # Tester la connexion
    with engine.connect() as conn:
        print("✓ Connexion Neon DB établie avec succès")
except Exception as e:
    print("Erreur de connexion à Neon DB :", e)

# Charger les données du S3 bucket dans Neon DB PostgreSQL

# Insérer les données dans Neon DB
df.to_sql('all_data', engine, if_exists='replace', index=False)
print("✓ Données chargées dans Neon DB avec succès")


# Vérifier les données chargées
with engine.connect() as conn:
    text_query = text("SELECT hotel_name FROM all_data LIMIT 3")
    result = conn.execute(text_query)
    print(result.fetchall())

# top5 des destinations meteo
# probleme tout est dans la meme table on va faire une Common Table Expression (CTE) pour classer les villes par temperature moyenne sur 7 jours
# puis prendre la premiere de chaque ville et les trier pour prendre les 5 meilleures
# ajouter un numero par ville et separer avec le partition (point reprise cours data analyst) ROW_NUMBER() OVER (PARTITION BY city ORDER BY moy_temp_day_7d DESC) as rn 
top5_meteo = """
WITH ranked_cities AS (
    SELECT
        city,
        moy_temp_day_7d,
        condition_meteo,
        lon,
        lat,
        ROW_NUMBER() OVER (PARTITION BY city ORDER BY moy_temp_day_7d DESC) as rn
    FROM all_data
    WHERE moy_temp_day_7d IS NOT NULL
)
SELECT
    city,
    moy_temp_day_7d,
    condition_meteo,
    lon,
    lat
FROM ranked_cities
WHERE rn = 1
ORDER BY moy_temp_day_7d DESC
LIMIT 5
"""

df_top5_meteo = pd.read_sql(top5_meteo, engine)
print(df_top5_meteo[['city', 'moy_temp_day_7d', 'condition_meteo', 'lon', 'lat']])

# le graph
fig = px.scatter_map(df_top5_meteo, lat='lat', lon='lon', color='moy_temp_day_7d', size = 'moy_temp_day_7d', hover_name='city',
                    hover_data={
                        'city': True,
                        'moy_temp_day_7d': ':.1f',
                        'condition_meteo': False
                    })
fig.update_layout(title='Top des destinations en France avec la meilleure météo (température moyenne sur 7 jours)',
                  mapbox_style='open-street-map',
                  height=600)
fig.show()


# top hotel sur bayonne

hotels_bayonne = """
SELECT
    hotel_name,
    city,
    notes,
    hotel_latitude,
    hotel_longitude,
    commentaires
FROM all_data
WHERE city = 'Bayonne'
ORDER BY notes DESC
LIMIT 10
"""

df_top10_bayonne = pd.read_sql(hotels_bayonne, engine)
print(df_top10_bayonne[['hotel_name', 'notes', 'hotel_latitude', 'hotel_longitude', 'commentaires']])

# le graph

fig2 = px.scatter_map(df_top10_bayonne, lat='hotel_latitude', lon='hotel_longitude', color='notes',size='notes', hover_name='hotel_name',
                    hover_data={
                        'city': True,
                        'notes': ':.1f',
                        'hotel_name': False
                    })
fig2.update_layout(title='Top des hôtels à Bayonne avec la meilleure note',
                  mapbox_style='open-street-map',
                  height=600)
fig2.show()

