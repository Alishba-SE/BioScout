# data_importer.py
import pandas as pd
import requests
from config import INATURALIST_API_URL, GBIF_API_URL, ISLAMABAD_BOUNDS
from database import df_to_db, query_db
import os

def refresh_observation_data():
    """Load observations from database"""
    return query_db("SELECT * FROM observations ORDER BY date_observed DESC")

def import_inaturalist_data():
    """Fetch data from iNaturalist API"""
    params = {
        'nelat': ISLAMABAD_BOUNDS['max_lat'],
        'nelng': ISLAMABAD_BOUNDS['max_lon'],
        'swlat': ISLAMABAD_BOUNDS['min_lat'],
        'swlng': ISLAMABAD_BOUNDS['min_lon'],
        'per_page': 50,
        'quality_grade': 'research'
    }
    
    response = requests.get(INATURALIST_API_URL, params=params)
    data = response.json()
    
    observations = []
    for result in data.get('results', []):
        obs = {
            'species_name': result['taxon'].get('name', ''),
            'common_name': result['taxon'].get('preferred_common_name', ''),
            'date_observed': result.get('observed_on', ''),
            'latitude': result.get('latitude'),
            'longitude': result.get('longitude'),
            'location': result.get('place_guess', ''),
            
            'notes': f"iNaturalist observation by {result.get('user', {}).get('login', 'anonymous')}",
            'source': 'iNaturalist'
        }
        observations.append(obs)
    
    df = pd.DataFrame(observations)
    df_to_db(df, 'observations')
    return df

def import_gbif_data():
    """Fetch data from GBIF API"""
    params = {
        'decimalLatitude': f"{ISLAMABAD_BOUNDS['min_lat']},{ISLAMABAD_BOUNDS['max_lat']}",
        'decimalLongitude': f"{ISLAMABAD_BOUNDS['min_lon']},{ISLAMABAD_BOUNDS['max_lon']}",
        'limit': 50
    }
    
    response = requests.get(GBIF_API_URL, params=params)
    data = response.json()
    
    observations = []
    for result in data.get('results', []):
        obs = {
            'species_name': result.get('scientificName', ''),
            'common_name': result.get('vernacularName', ''),
            'date_observed': result.get('eventDate', ''),
            'latitude': result.get('decimalLatitude'),
            'longitude': result.get('decimalLongitude'),
            'location': result.get('locality', ''),
            
            'notes': f"GBIF record from {result.get('datasetName', 'unknown dataset')}",
            'source': 'GBIF'
        }
        observations.append(obs)
    
    df = pd.DataFrame(observations)
    df_to_db(df, 'observations')
    return df