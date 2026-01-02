import requests
import time
import pandas as pd
import dotenv
import os


dotenv.load_dotenv()
API_KEY_KAYAK = os.getenv("API_KEY_KAYAK")

df_cities = pd.read_csv('../data/cities_france_geocoded.csv')


# verifier que la clé api est bien chargée
print(f"Clé API chargée : {API_KEY_KAYAK is not None}")
if API_KEY_KAYAK:
    print(f"Premiers caractères : {API_KEY_KAYAK[:8]}...")
if not API_KEY_KAYAK:
    raise ValueError("La clé API n'a pas été trouvée. Veuillez vérifier le fichier .env")

meteo_liste = []

for i in range(len(df_cities)):
    city = df_cities.loc[i, 'city']
    lat = df_cities.loc[i, 'lat']
    lon = df_cities.loc[i, 'lon']

    # Appel de l'API
    url = f'https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&exclude=minutely,hourly&appid={API_KEY_KAYAK}'
    parameters = {'units': 'metric', 'lang': 'fr'} #metre en francais sinon par defaut en anglais
    response = requests.get(url, params=parameters)

    if response.status_code == 200: # Succes si get status 200
        data = response.json()
        daily_data = data.get('daily', [])

        if daily_data:
            # Prendre seulement les 7 premiers jours
            daily_7days = daily_data[:7]

            # Extraire les températures
            temp_max_list = [day['temp']['max'] for day in daily_7days]
            temp_min_list = [day['temp']['min'] for day in daily_7days]
            temp_day_list = [day['temp']['day'] for day in daily_7days]
            pluie_list = [day.get('rain', 0) for day in daily_7days]

            # Calculer les moyennes sur 7 jours
            moy_temp_max = round(sum(temp_max_list) / len(temp_max_list), 2)
            moy_temp_min = round(sum(temp_min_list) / len(temp_min_list), 2)
            moy_temp_day = round(sum(temp_day_list) / len(temp_day_list), 2)
            moy_pluie = round(sum(pluie_list) / len(pluie_list), 2)

            # Condition météo la plus fréquente
            meteo_conditions = [day['weather'][0]['description'] for day in daily_7days]
            meteo_frequente= max(set(meteo_conditions), key=meteo_conditions.count) # avec max on prend la condition la plus fréquente et selon les key word count

            # Stocker les résultats
            meteo_liste.append({
                'city': city,
                'lat': lat,
                'lon': lon,
                'moy_temp_max_7d': moy_temp_max,
                'moy_temp_min_7d': moy_temp_min,
                'moy_temp_day_7d': moy_temp_day,
                'moy_pluie_7d': moy_pluie,
                'condition_meteo': meteo_frequente
            })

            print(f"✓ {i+1}/{len(df_cities)} - {city}: OK") # Succès alors message OK sur le numero ville sur 35
    else:
        print(f"✗ {i+1}/{len(df_cities)} - {city}: ERREUR {response.status_code}") # Erreur alors message ERREUR avec code statut

    # Délai pour respecter les limites de l'API
    time.sleep(1)

# Créer le DataFrame final avec une ligne par ville
df_weather = pd.DataFrame(meteo_liste)

#apercu du dataframe
print(df_weather.head())

# Sauvegarder le dataframe dans un fichier csv
df_weather.to_csv('../data/cities_france_weather.csv', index=False)



