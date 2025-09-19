\# 🎬 God-Level Movie Recommender

---



\## Overview



This project is a sophisticated, "god-level" movie recommendation engine with a fully custom, cinematic user interface. It is designed to showcase advanced machine learning techniques, a robust backend architecture, and a polished, immersive frontend experience.



The application is powered by a definitive hybrid recommendation engine, fusing two expert models:

\*   \*\*A Content-Based "Creative DNA" Engine:\*\* Built with `scikit-learn`, this model analyzes a movie's core properties (genres, keywords, plot, cast, and director) to find films with a similar creative fingerprint.

\*   \*\*A Collaborative Filtering "Audience Taste" Engine:\*\* Built with the powerful `SVDpp` algorithm from the `surprise` library, this model learns from user rating patterns to find movies that are enjoyed by people with similar tastes.



\## Key Features



\*   \*\*Hybrid Recommendation Engine:\*\* Blends two powerful ML models to provide nuanced and highly relevant movie suggestions.

\*   \*\*Cinematic UI/UX:\*\* A fully custom frontend built with HTML, CSS, and JavaScript, designed to feel like a futuristic, holographic interface.

\*   \*\*Immersive Visual Effects:\*\* Features a subtle "black shimmer" animated background (Vanta.js), 3D interactive poster-hover effects, and seamless modal windows for a professional user experience.

\*   \*\*Real-time Poster \& Data Fetching:\*\* Integrates with the OMDb API to fetch movie posters and plot details on the fly, with a robust caching system for performance.

\*   \*\*Fully Automated ML Pipelines:\*\* All data processing and model training steps are contained in reusable, automated Python scripts.



\## Tech Stack



\*   \*\*Backend:\*\* Python, Flask

\*   \*\*Machine Learning:\*\* Pandas, Scikit-Learn, Surprise (SVDpp), NumPy, Joblib

\*   \*\*Frontend:\*\* HTML5, CSS3, JavaScript

\*   \*\*UI Effects:\*\* Vanta.js, Vanilla-Tilt.js

\*   \*\*Environment:\*\* Conda



\## How to Run Locally



1\.  \*\*Clone the repository:\*\*

&nbsp;   ```bash

&nbsp;   git clone <your-repo-url>

&nbsp;   ```

2\.  \*\*Set up the Conda environment:\*\*

&nbsp;   ```bash

&nbsp;   conda create --name godlevel\_rec python=3.11

&nbsp;   conda activate godlevel\_rec

&nbsp;   pip install -r requirements.txt

&nbsp;   ```

3\.  \*\*Train the models:\*\*

&nbsp;   \*   `python source\_code/components/final\_model\_training.py`

&nbsp;   \*   `python source\_code/components/svdpp\_model\_training.py`

4\.  \*\*Run the application:\*\*

&nbsp;   \*   Set your API key: `$env:OMDB\_API\_KEY = "YOUR\_KEY\_HERE"`

&nbsp;   \*   `python app.py`

