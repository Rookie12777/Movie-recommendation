import os
import pandas as pd
import requests
import logging
from tqdm import tqdm

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Get the API key securely from the environment variable
API_KEY = os.getenv('OMDB_API_KEY')
OMDB_URL = 'http://www.omdbapi.com/'

# Define file paths relative to the project root
RAW_DATA_PATH = os.path.join('01_Data', '01_Raw', 'ml-latest-small')
PROCESSED_DATA_PATH = os.path.join('01_Data', '02_Processed')
OUTPUT_FILE = os.path.join(PROCESSED_DATA_PATH, 'movies_enriched.csv')

# --- Main Script Logic ---
def fetch_movie_data(imdb_id):
    """Fetches movie data from OMDb API for a given IMDb ID."""
    params = {'i': f'tt{imdb_id}', 'apikey': API_KEY}
    try:
        response = requests.get(OMDB_URL, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
        data = response.json()
        if data.get('Response') == 'True':
            return {
                'imdbId': imdb_id,
                'poster': data.get('Poster'),
                'plot': data.get('Plot'),
                'genre': data.get('Genre'),
                'imdbRating': data.get('imdbRating', 'N/A')
            }
    except requests.exceptions.RequestException as e:
        logging.warning(f"Request failed for IMDb ID {imdb_id}: {e}")
    return None

def main():
    """
    Main function to run the data enrichment pipeline.
    """
    if not API_KEY:
        logging.error("OMDB_API_KEY environment variable not set. Please set it before running.")
        return

    logging.info("Starting dataset enrichment process...")

    # Load the necessary raw files
    movies_df = pd.read_csv(os.path.join(RAW_DATA_PATH, 'movies.csv'))
    links_df = pd.read_csv(os.path.join(RAW_DATA_PATH, 'links.csv'))

    # Merge to link movieId with imdbId
    movies_with_links = pd.merge(movies_df, links_df, on='movieId')
    
    enriched_data = []
    
    # Use tqdm for a progress bar
    logging.info(f"Fetching data for {len(movies_with_links)} movies from OMDb. This will take a while...")
    for _, row in tqdm(movies_with_links.iterrows(), total=movies_with_links.shape[0], desc="Enriching Movies"):
        imdb_id = str(row['imdbId']).zfill(7) # Ensure IMDb ID has leading zeros
        movie_details = fetch_movie_data(imdb_id)
        if movie_details:
            enriched_data.append(movie_details)
            
    # Convert the list of dictionaries to a DataFrame
    enriched_df = pd.DataFrame(enriched_data)

    # Merge the new data back with the original movies DataFrame
    final_df = pd.merge(movies_with_links, enriched_df, on='imdbId', how='left')

    # Save the final, supercharged dataset
    os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)
    final_df.to_csv(OUTPUT_FILE, index=False)
    
    logging.info(f"Enrichment complete! New dataset saved to: {OUTPUT_FILE}")
    logging.info(f"Successfully enriched {len(enriched_df)} out of {len(movies_with_links)} movies.")


if __name__ == "__main__":
    main()