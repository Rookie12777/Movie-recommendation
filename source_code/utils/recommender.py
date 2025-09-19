# File: God_Level_Movie_Recommender/source_code/utils/recommender.py (FINAL - Hybrid + Genre Discovery)

import os, joblib, logging, pandas as pd, json, requests, time, ast
from surprise.dump import load as surprise_load
from sklearn.metrics.pairwise import cosine_similarity
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_session():
    session = requests.Session(); retry = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry); session.mount('http://', adapter); session.mount('https://', adapter)
    return session

class MovieRecommender:
    def __init__(self):
        self.model_path = os.path.join('03_Models'); self.processed_data_path = os.path.join('01_Data', '02_Processed')
        self.cache_path = os.path.join(self.processed_data_path, 'omdb_cache.json'); self.api_key = os.getenv('OMDB_API_KEY')
        self.omdb_url = 'http://www.omdbapi.com/'; self.session = create_session(); self.cache = self._load_cache()
        
        self.content_movies_df, self.content_sim, self.content_title_to_index = None, None, None
        self.svdpp_algo, self.svdpp_sim, self.id_to_title_map, self.title_to_id_map = None, None, {}, {}
        self.genre_map = {}; self.all_genres = []

    def load_artifacts(self):
        try:
            logging.info("Loading Content 'Creative DNA' model artifacts...")
            self.content_movies_df = joblib.load(os.path.join(self.model_path, 'movies_df.joblib'))
            self.content_sim = joblib.load(os.path.join(self.model_path, 'cosine_sim.joblib'))
            self.content_title_to_index = joblib.load(os.path.join(self.model_path, 'title_to_index.joblib'))

            logging.info("Loading SVDpp 'Audience Taste' model artifacts...")
            _, self.svdpp_algo = surprise_load(os.path.join(self.model_path, 'svdpp_model.dump'))
            item_factors = self.svdpp_algo.qi
            self.svdpp_sim = cosine_similarity(item_factors)
            
            movies_map_df = pd.read_csv(os.path.join(os.path.join('01_Data', '01_Raw', 'ml-latest-small'), 'movies.csv'))
            for _, row in movies_map_df.iterrows():
                try:
                    inner_id = self.svdpp_algo.trainset.to_inner_iid(row['movieId'])
                    self.id_to_title_map[inner_id] = row['title']
                    self.title_to_id_map[row['title']] = inner_id
                except ValueError: continue

            self._create_genre_map()
            logging.info("All your models have been loaded and prepared successfully.")
            return True
        except Exception as e:
            logging.error(f"FATAL: Could not load all model artifacts. Please run both training scripts. Error: {e}")
            return False

    def get_recommendations(self, movie_title, num_recommendations=10):
        source_genres = set(self.genre_map.get(movie_title, []))
        if not source_genres: return None, f"Could not determine genre for '{movie_title}'."
        
        candidate_pool = []
        if movie_title in self.content_title_to_index: candidate_pool.extend(self._get_content_recs(movie_title, num_recs=20))
        if movie_title in self.title_to_id_map: candidate_pool.extend(self._get_svdpp_recs(movie_title, num_recs=20))
        
        unique_candidates = list(dict.fromkeys(candidate_pool))
        guarded_recs = []
        for movie in unique_candidates:
            if len(guarded_recs) >= num_recommendations: break
            if source_genres.intersection(set(self.genre_map.get(movie, []))):
                guarded_recs.append(movie)
        
        final_recs = [rec for rec in guarded_recs if rec != movie_title]
        if not final_recs: return None, f"Could not find any relevant recommendations for '{movie_title}'."
        
        return [rec for title in final_recs if (rec := self._get_movie_details(title))], None

    # --- NEW: Recommendation by Genre Logic ---
    def get_recommendations_by_genre(self, genre, num_recommendations=10):
        if self.content_movies_df is None: return None, "Movie data not loaded."
        
        # Filter movies that contain the specified genre in their genre list
        genre_movies = self.content_movies_df[self.content_movies_df['genres_cleaned'].str.contains(genre.replace(' ', ''), case=False, na=False)]
        if genre_movies.empty: return [], None

        # Sort by popularity and rating to find the "top" movies
        genre_movies = genre_movies.sort_values(by=['vote_count', 'vote_average'], ascending=False)
        top_movies_titles = genre_movies.head(num_recommendations)['title'].tolist()
        
        return [rec for title in top_movies_titles if (rec := self._get_movie_details(title))], None

    def get_movie_list(self):
        return sorted(self.content_movies_df['title'].tolist()) if self.content_movies_df is not None else []

    def _get_content_recs(self, title, num_recs):
        idx = self.content_title_to_index[title]
        sim_scores = sorted(list(enumerate(self.content_sim[idx])), key=lambda x: x[1], reverse=True)[1:num_recs+1]
        return self.content_movies_df['title'].iloc[[i[0] for i in sim_scores]].tolist()

    def _get_svdpp_recs(self, title, num_recs):
        try:
            inner_id = self.title_to_id_map[title]
            sim_scores = sorted(list(enumerate(self.svdpp_sim[inner_id])), key=lambda x: x[1], reverse=True)[1:num_recs+1]
            return [self.id_to_title_map[i[0]] for i in sim_scores]
        except KeyError: return []

    def _create_genre_map(self):
        all_genres_set = set()
        try:
            for _, row in self.content_movies_df.iterrows():
                genres = [g['name'] for g in ast.literal_eval(row['genres'])] if isinstance(row['genres'], str) else []
                if genres:
                    self.genre_map[row['title']] = genres
                    all_genres_set.update(genres)
            self.all_genres = sorted(list(all_genres_set))
            logging.info("Successfully built the master genre map.")
        except Exception as e: logging.error(f"Failed to build genre map: {e}")

    # ... (_get_movie_details and cache functions are unchanged)
    def _get_movie_details(self, title):
        if title in self.cache: return self.cache[title]
        if not self.api_key: return {'title': title, 'poster': 'N/A', 'plot': 'API key not configured.'}
        time.sleep(0.05)
        clean_title = title.split(' (')[0]
        params = {'t': clean_title, 'apikey': self.api_key}
        try:
            response = self.session.get(self.omdb_url, params=params, timeout=5)
            response.raise_for_status(); data = response.json()
            if data.get('Response') == 'True':
                details = {'title': title, 'poster': data.get('Poster'), 'plot': data.get('Plot')}
                self.cache[title] = details; self._save_cache(); return details
            else: self.cache[title] = {'title': title, 'poster': 'N/A', 'plot': data.get('Error')}
        except (json.JSONDecodeError, requests.exceptions.RequestException) as e: logging.error(f"API request failed for '{title}': {e}")
        return {'title': title, 'poster': 'N/A', 'plot': 'Details unavailable.'}
    def _load_cache(self):
        if os.path.exists(self.cache_path):
            with open(self.cache_path, 'r') as f: return json.load(f)
        return {}
    def _save_cache(self):
        with open(self.cache_path, 'w') as f: json.dump(self.cache, f, indent=4)