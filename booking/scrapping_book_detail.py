import pandas as pd
from pathlib import Path
import scrapy
from scrapy.crawler import CrawlerProcess
import random

# Charger les données des hotels
df_hotels = pd.read_csv('../data/hotels_france_booking.csv')

# Définir le Spider Scrapy
class HotelDetailsSpider1(scrapy.Spider):
    name= "hotel_details"

    # stocker les résultats
    results = []

    #multi_agent settings
    user_agent_list = {
        'USER_AGENT_1': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'USER_AGENT_2': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'USER_AGENT_3': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'USER_AGENT_4': 'Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1',
        'USER_AGENT_5': 'Mozilla/5.0 (iPad; CPU OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1'    
    }
    # Cookie de consentement pour contourner les pop-ups
    CONSENT_COOKIE = (
    "OptanonConsent=isIABGlobal=false&datestamp=2025-10-01T12:00:00.000Z&"
    "version=202404.1&interactionCount=1&groups=1:1,2:1,3:1,4:1"
    )

    custom_settings = {
        'USER_AGENT': random.choice(list(user_agent_list.values())),
        'ROBOTSTXT_OBEY': False,
        'CONCURRENT_REQUESTS': 1,
        'DOWNLOAD_DELAY': 5,
        'COOKIES_ENABLED': True,
        #AutoThrottle (cours)
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_START_DELAY': 5,
        'AUTOTHROTTLE_MAX_DELAY': 60,
        'AUTOTHROTTLE_TARGET_CONCURRENCY': 1.0,
        'AUTOTHROTTLE_DEBUG': False,
        'REQUEST_FINGERPRINTER_IMPLEMENTATION': '2.7',
        'LOG_LEVEL': 'INFO',
        # debug forum reddit
        'DEFAULT_REQUEST_HEADERS': {
            'Cookie': CONSENT_COOKIE,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
            "DNT": "1",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
        }
    }

    # Initialisation avec les données des hôtels
    def __init__(self, hotels_data=None, *args, **kwargs):
        super(HotelDetailsSpider1, self).__init__(*args, **kwargs)
        self.hotels_data = hotels_data if hotels_data else []
        HotelDetailsSpider1.results = []

    # Générer les requêtes de départ
    def start_requests(self):
        """Générer les URLs pour chaque hôtel"""
        for hotel_info in self.hotels_data:
            hotel_url = hotel_info.get('url')
            if hotel_url:
                yield scrapy.Request(
                    url=hotel_url,
                    callback=self.parse,
                    meta={'hotel_info': hotel_info},
                    dont_filter=True
            )

    # Parser les détails de l'hôtel
    def parse(self, response):
        hotel = response.meta['hotel_info'].copy()
        hotel_name = hotel.get('hotel_name', 'Unknown')

        try:
            adresses = response.css('div.b99b6ef58f.cb4b7a25d9.b06461926f::text').getall()
            if not adresses:
                adresses = response.xpath('/html/body/div[4]/div/div[4]/main/div/div[1]/div[1]/div[2]/div[4]/div[3]/div/div/div/div/div/span[1]/button/div/text()').getall()

            coordonnees_gps = response.css('a[data-atlas-latlng]::attr(data-atlas-latlng)').getall()
            if not coordonnees_gps:
                coordonnees_gps = response.xpath('/html/body/div[4]/div/div[4]/main/div/div[1]/div[1]/div[2]/div[4]/div[3]/div/div/div/div/div/a').getall()
            
            commentaires = response.css('p[data-testid="property-description"]::text').getall()
            if not commentaires:
                commentaires = response.xpath('/html/body/div[4]/div/div[4]/main/div/div[2]/div[1]/div[1]/div[1]/div[1]/div/div/p[1]/text()').getall()
            
            notes = response.css('div.f63b14ab7a.dff2e52086::text').getall()
            if not notes:
                notes = response.xpath('/html/body/div[4]/div/div[4]/main/div/div[1]/div[1]/div[4]/div/div[1]/div[1]/div/div[1]/a/div/div/div/div[2]').getall()
            
            hotel['adresse'] = adresses
            hotel['coordonnees_gps'] = coordonnees_gps
            hotel['commentaires'] = commentaires
            hotel['notes'] = notes
            HotelDetailsSpider1.results.append(hotel)
            yield hotel
            #print pour valider le scraping et voir le code
            self.logger.info(f"✓ Scraped {hotel_name}: Adresse({len(adresses)}), Coordonnées({len(coordonnees_gps)}), Commentaires({len(commentaires)}), Notes({len(notes)})")


        except Exception as e: # remplacer par des None si erreur
            self.logger.error(f"Erreur lors du scraping de {hotel_name}: {e}")
            hotel['adresse'] = None
            hotel['coordonnees_gps'] = None
            hotel['commentaires'] = None
            hotel['notes'] = None
            HotelDetailsSpider1.results.append(hotel)
            yield hotel
            #print de l'erreur
            self.logger.info(f"✗ Scraped {hotel_name} with errors.")


# Configurer et lancer le crawler
process = CrawlerProcess()
process.crawl(HotelDetailsSpider1, hotels_data=df_hotels.to_dict('records'))
process.start()

# Après le crawl, récupérer les résultats
scraped_data = HotelDetailsSpider1.results
df_detailed = pd.DataFrame(scraped_data)
# stocker les résultats dans un fichier CSV
df_detailed.to_csv('../data/hotel_details.csv', index=False)

