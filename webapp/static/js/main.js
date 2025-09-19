// File: God_Level_Movie_Recommender/webapp/static/js/main.js (with Genre Discovery Hub)

// --- 1. Vanta.js Activation ---
document.addEventListener('DOMContentLoaded', function() {
  if (document.getElementById('vanta-bg')) {
    VANTA.WAVES({
      el: "#vanta-bg", mouseControls: true, touchControls: true, gyroControls: false, minHeight: 200.00,
      minWidth: 200.00, scale: 1.00, scaleMobile: 1.00, color: 0x101010, shininess: 80.00,
      waveHeight: 15.00, waveSpeed: 0.55, zoom: 0.90
    });
  }
});

// --- 2. Cinematic Letterbox Reveal ---
window.addEventListener('load', () => {
  setTimeout(() => { document.body.classList.add('revealed'); }, 200);
});

// --- 3. Discovery Hub Tab Management ---
const tabs = document.querySelectorAll('.tab-button');
const tabContents = document.querySelectorAll('.tab-content');

tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        // Deactivate all tabs and content
        tabs.forEach(item => item.classList.remove('active'));
        tabContents.forEach(item => item.classList.remove('active'));

        // Activate the clicked tab and its content
        tab.classList.add('active');
        document.getElementById(tab.dataset.tab).classList.add('active');
    });
});

// --- 4. Recommendation Logic ---
const outputDiv = document.getElementById('recommendation-output');

// By Movie Form
document.getElementById('recommendation-form').addEventListener('submit', async function(event) {
    event.preventDefault();
    outputDiv.innerHTML = '<h2 class="loading-text">Summoning Recommendations...</h2>';
    try {
        const response = await fetch('/recommend', { method: 'POST', body: new FormData(this) });
        const data = await response.json();
        displayResults(data);
    } catch (error) {
        handleError(error);
    }
});

// --- NEW: By Genre Form ---
document.getElementById('genre-recommendation-form').addEventListener('submit', async function(event) {
    event.preventDefault();
    outputDiv.innerHTML = '<h2 class="loading-text">Finding Top Movies...</h2>';
    try {
        const response = await fetch('/recommend_by_genre', { method: 'POST', body: new FormData(this) });
        const data = await response.json();
        displayResults(data);
    } catch (error) {
        handleError(error);
    }
});

// --- Helper functions for displaying results ---
function displayResults(data) {
    outputDiv.innerHTML = ''; 
    if (data.error) {
        outputDiv.innerHTML = `<p class="error">${data.error}</p>`;
    } else if (data.recommendations && data.recommendations.length > 0) {
        displayRecommendationCards(data.recommendations);
    } else {
        outputDiv.innerHTML = `<p class="error">No recommendations found.</p>`;
    }
}

function handleError(error) {
    outputDiv.innerHTML = `<p class="error">An unexpected error occurred. Please try again.</p>`;
    console.error('Error:', error);
}

// --- 5. Functions to Display Cards and Handle Modal Clicks ---
function displayRecommendationCards(recommendations) {
    // ... (This function remains unchanged)
    recommendations.forEach((movie, index) => {
        const card = document.createElement('div');
        card.className = 'movie-card';
        card.style.animationDelay = `${index * 0.1}s`;
        const posterSrc = (movie.poster && movie.poster !== 'N/A') ? movie.poster : 'https://via.placeholder.com/200x300.png?text=No+Poster';
        card.innerHTML = `<img src="${posterSrc}" alt="${movie.title} Poster"><h3>${movie.title}</h3>`;
        card.addEventListener('click', () => openMovieModal(movie.title));
        outputDiv.appendChild(card);
    });
}

async function openMovieModal(movieTitle) {
    // ... (This function remains unchanged)
    const modal = document.getElementById('movie-modal');
    const modalContent = modal.querySelector('.modal-content');
    modalContent.innerHTML = '<h2 class="loading-text">Loading Details...</h2>';
    modal.classList.add('visible');
    try {
        const response = await fetch(`/movie/${encodeURIComponent(movieTitle)}`);
        if (!response.ok) throw new Error('Failed to load movie details.');
        const detailsHtml = await response.text();
        modalContent.innerHTML = detailsHtml + '<button class="modal-close-button">&times;</button>';
        modalContent.querySelector('.modal-close-button').addEventListener('click', () => { modal.classList.remove('visible'); });
    } catch (error) {
        modalContent.innerHTML = `<p class="error">${error.message}</p><button class="modal-close-button">&times;</button>`;
        modalContent.querySelector('.modal-close-button').addEventListener('click', () => modal.classList.remove('visible'));
    }
}

document.getElementById('movie-modal').addEventListener('click', (event) => {
    if (event.target === event.currentTarget) { event.currentTarget.classList.remove('visible'); }
});

// --- 6. Parallax Scrolling Effect ---
window.addEventListener('scroll', function() {
    // ... (This function remains unchanged)
  const parallaxBg = document.getElementById('vanta-bg');
  if (parallaxBg) {
    const yOffset = window.pageYOffset;
    parallaxBg.style.transform = `translateY(${yOffset * 0.5}px)`;
  }
});

// --- 7. Initialize Vanilla Tilt for the Glass Effect ---
VanillaTilt.init(document.querySelectorAll("[data-tilt]"), {
    // ... (This function remains unchanged)
    max: 8, speed: 400, glare: true, "max-glare": 0.3
});