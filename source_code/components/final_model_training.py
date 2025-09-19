# File: God_Level_Movie_Recommender/source_code/components/final_model_training.py

import os, pandas as pd, ast, joblib, logging
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_director(obj):
    try:
        for i in ast.literal_eval(obj):
            if i['job'] == 'Director': return i['name'].replace(' ', '')
    except (ValueError, SyntaxError): pass
    return ''

def get_top_3_actors(obj):
    try:
        return ' '.join([i['name'].replace(' ', '') for i in ast.literal_eval(obj)[:3]])
    except (ValueError, SyntaxError): return ''

def get_genres_and_keywords(obj):
    try:
        return ' '.join([i['name'].replace(' ', '') for i in ast.literal_eval(obj)])
    except (ValueError, SyntaxError): return ''

def create_feature_soup(df):
    return (df['overview'].fillna('') + ' ' + df['genres_cleaned'] + ' ' + df['keywords_cleaned'] + ' ' + df['actors'] + ' ' + df['director'])

def train_and_save_model():
    logging.info("Building the definitive Content 'Creative DNA' model...")
    raw_data_path = os.path.join('01_Data', '01_Raw')
    model_output_path = os.path.join('03_Models')
    
    movies_df = pd.read_csv(os.path.join(raw_data_path, 'tmdb_5000_movies.csv'))
    credits_df = pd.read_csv(os.path.join(raw_data_path, 'tmdb_5000_credits.csv'))
    movies_df = movies_df.merge(credits_df, on='title')
    
    logging.info("Applying your creative feature engineering...")
    movies_df['genres_cleaned'] = movies_df['genres'].apply(get_genres_and_keywords)
    movies_df['keywords_cleaned'] = movies_df['keywords'].apply(get_genres_and_keywords)
    movies_df['actors'] = movies_df['cast'].apply(get_top_3_actors)
    movies_df['director'] = movies_df['crew'].apply(get_director)
    movies_df['soup'] = create_feature_soup(movies_df)
    
    logging.info("Vectorizing text and computing cosine similarity...")
    count = CountVectorizer(stop_words='english')
    count_matrix = count.fit_transform(movies_df['soup'])
    cosine_sim_metadata = cosine_similarity(count_matrix, count_matrix)
    title_to_index = pd.Series(movies_df.index, index=movies_df['title'])
    
    os.makedirs(model_output_path, exist_ok=True)
    joblib.dump(movies_df, os.path.join(model_output_path, 'movies_df.joblib'))
    joblib.dump(cosine_sim_metadata, os.path.join(model_output_path, 'cosine_sim.joblib'))
    joblib.dump(title_to_index, os.path.join(model_output_path, 'title_to_index.joblib'))
    
    logging.info("Content model (movies_df, cosine_sim, title_to_index) saved successfully!")

if __name__ == "__main__":
    train_and_save_model()