# File: God_Level_Movie_Recommender/app.py (FINAL - Hybrid + Genre Discovery)

# Final version for deployment

from flask import Flask, render_template, request, jsonify
from source_code.utils.recommender import MovieRecommender
# ... the rest of the file is unchanged
import logging

# In app.py
app = Flask(__name__, template_folder='webapp/templates', static_folder='webapp/static')
logging.basicConfig(level=logging.INFO)

recommender = MovieRecommender()
model_loaded = recommender.load_artifacts()

@app.route('/', methods=['GET'])
def home():
    if not model_loaded:
        return "Error: Could not load model artifacts. Please run both training scripts.", 500
    
    return render_template('index.html', 
                           movie_titles=recommender.get_movie_list(),
                           all_genres=recommender.all_genres)

@app.route('/movie/<string:movie_title>')
def movie_details(movie_title):
    details = recommender._get_movie_details(movie_title)
    if not details or details.get('poster') == 'N/A':
        return "Movie details not found.", 404
    return render_template('details.html', movie=details)

@app.route('/recommend', methods=['POST'])
def recommend():
    if not model_loaded: return jsonify({'error': 'Models are not available.'}), 500
    movie_title = request.form.get('movie_title')
    if not movie_title: return jsonify({'error': 'Movie title is required.'}), 400
    recommendations, error = recommender.get_recommendations(movie_title)
    if error: return jsonify({'error': error}), 404
    return jsonify({'recommendations': recommendations})

@app.route('/recommend_by_genre', methods=['POST'])
def recommend_by_genre():
    if not model_loaded: return jsonify({'error': 'Models are not available.'}), 500
    genre = request.form.get('genre')
    if not genre: return jsonify({'error': 'Genre is required.'}), 400
    recommendations, error = recommender.get_recommendations_by_genre(genre)
    if error: return jsonify({'error': error}), 404
    return jsonify({'recommendations': recommendations})

if __name__ == '__main__':
    app.run(debug=True, port=8080)