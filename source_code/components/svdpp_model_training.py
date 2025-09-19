# File: God_Level_Movie_Recommender/source_code/components/svdpp_model_training.py

import os, pandas as pd, logging
from surprise import SVDpp, Dataset, Reader
from surprise.dump import dump

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def train_and_save_svdpp_model():
    logging.info("Starting the SVDpp 'Audience Taste' model training process...")
    raw_data_path = os.path.join('01_Data', '01_Raw', 'ml-latest-small')
    model_output_path = os.path.join('03_Models')
    model_filepath = os.path.join(model_output_path, 'svdpp_model.dump')

    logging.info("Loading ratings data...")
    try:
        ratings = pd.read_csv(os.path.join(raw_data_path, 'ratings.csv'))
    except FileNotFoundError as e:
        logging.error(f"Could not find ratings.csv: {e}"); return

    reader = Reader(rating_scale=(0.5, 5))
    data = Dataset.load_from_df(ratings[['userId', 'movieId', 'rating']], reader)
    trainset = data.build_full_trainset()
    
    algo = SVDpp(n_factors=50, n_epochs=25, random_state=42, verbose=True)
    logging.info("Training the SVDpp model... (This may take several minutes)")
    algo.fit(trainset)

    logging.info(f"Training complete. Saving model to {model_filepath}...")
    os.makedirs(model_output_path, exist_ok=True)
    dump(model_filepath, algo=algo)
    logging.info("SVDpp model saved successfully.")

if __name__ == '__main__':
    train_and_save_svdpp_model()