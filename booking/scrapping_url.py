# Imports lib
import scrapy
from scrapy.crawler import CrawlerProcess
import pandas as pd
from urllib.parse import quote
import json


# Charger les données des villes
df_cities = pd.read_csv('../data/cities_france_geocoded.csv')


# Définir le Spider Scrapy
class BookingSpider(scrapy.Spider):
    name = 'booking_hotels'
    
    # Variable de classe pour stocker les résultats
    results = []
    
    # Paramètres personnalisés du Spider vu dans les forums de ce qui ont scrappé le site
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'ROBOTSTXT_OBEY': False, # les custom setting booking interdise le scrapping avec robots.txt donc on le désactive reco forums
        'CONCURRENT_REQUESTS': 1, # vu dans les forums mettre un request à la fois
        'DOWNLOAD_DELAY': 3,  # mettre un delai car booking est strict et selon les forums il est prisé de le faire
        'COOKIES_ENABLED': True, # il faut activier les cookies pour booking, recommendation forums
        'LOG_LEVEL': 'INFO' #
    }
    
    # Initialisation avec les données des villes et le nombre max d'hôtels à scrapper par ville
    def __init__(self, cities_data=None, max_hotels=20, *args, **kwargs):
        super(BookingSpider, self).__init__(*args, **kwargs)
        self.cities_data = cities_data if cities_data else []
        self.max_hotels = max_hotels
        BookingSpider.results = []  # Réinitialiser les résultats à chaque exécution
    
    # Générer les requêtes de départ
    def start_requests(self):
        """Générer les URLs pour chaque ville"""
        for city_info in self.cities_data:
            city_id = city_info['id']
            city_name = city_info['city']
            
            # URL Booking.com
            city_encoded = quote(f"{city_name}, France")
            url = f"https://www.booking.com/searchresults.fr.html?ss={city_encoded}&order=review_score_and_price"
            
            yield scrapy.Request(
                url=url,
                callback=self.parse_hotels,
                meta={'city_id': city_id, 'city_name': city_name},
                dont_filter=True
            )
    
    # Parcourir les hôtels
    def parse_hotels(self, response):
        """Parser les hôtels"""
        city_id = response.meta['city_id']
        city_name = response.meta['city_name']
        self.logger.info(f"Scraping {city_name}...")
        
        # Trouver les cartes d'hôtels
        hotel_cards = response.css('div[data-testid="property-card"]')[:self.max_hotels]
        
        if not hotel_cards:
            print(f'Aucun hôtel trouvé pour {city_name}')
            return  # Arrêter le parsing si aucun hôtel n'est trouvé

        #extraite les données de chaque hotel avec les balises Css reco forums car il change souvent
        for card in hotel_cards:
            try:
                # Nom
                hotel_name = card.css('div[data-testid="title"]::text').get()
                if not hotel_name:
                    print('le nom n\'a pas été trouvé avec le scrapping')
                
                # Score
                score = card.css('div[data-testid="review-score"] div::text').get()
                if not score:
                    print('le score n\'a pas été trouvé avec le scrapping')
                
                # description
                description = card.css('div.fff1944c52::text').get()
                if not description:
                    print('la description n\'a pas été trouvée avec le scrapping')

                # URL
                hotel_url = card.css('a[data-testid="title-link"]::attr(href)').get()
                if not hotel_url:
                    print('l\'URL n\'a pas été trouvée avec le scrapping')

                # Vérification des données extraites
                if hotel_name != "N/A":
                    hotel_data = {
                        'city_id': city_id,
                        'city_name': city_name,
                        'hotel_name': hotel_name,
                        'score': score,
                        'detail': description,
                        'url': hotel_url
                    }
                    
                    # Stocker les résultats
                    BookingSpider.results.append(hotel_data)
                    yield hotel_data

           # Gestion des erreurs         
            except Exception as e:
                self.logger.error(f"Erreur: {e}")
                continue

# Fonction pour lancer le scrapping
BookingSpider.results = []
cities_list = df_cities.to_dict('records')
# Configurer le processus de crawling
process = CrawlerProcess(settings=BookingSpider.custom_settings)
# Lancer le spider
process.crawl(BookingSpider, cities_data=cities_list, max_hotels=20)
process.start()  # Bloque jusqu'à la fin du scraping

# Récupérer les résultats
scraped_data = BookingSpider.results
# Sauvegarder les résultats dans un fichier csv
df_results = pd.DataFrame(scraped_data)
df_results.to_csv('../data/hotels_france_booking.csv', index=False)

