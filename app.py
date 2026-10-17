import os
import requests
import streamlit as st
import pickle
import pandas as pd

# Page Configuration - Hide sidebar completely
st.set_page_config(
    page_title="Movie Recommender",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Constants & Default Settings
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "8265bd1679663a7ea12ac168da84d2e8")
NUM_RECOMMENDATIONS = 8

# Custom CSS for Premium Dark Theme & Clean Grid Layout
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', 'Inter', sans-serif;
    }

    /* Completely hide sidebar and collapsed toggle arrow */
    [data-testid="stSidebar"], section[data-testid="stSidebar"] {
        display: none !important;
    }
    [data-testid="collapsedControl"] {
        display: none !important;
    }

    /* Background and containers */
    .stApp {
        background: radial-gradient(circle at 10% 20%, rgb(18, 20, 32) 0%, rgb(11, 12, 19) 90.2%);
        color: #e2e8f0;
    }

    /* Hero header */
    .hero-container {
        text-align: center;
        padding: 1.5rem 1rem 1rem 1rem;
        margin-bottom: 1.5rem;
    }

    .hero-title {
        font-size: 2.8rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.02em;
        margin-bottom: 0.35rem;
    }

    .hero-subtitle {
        font-size: 1.15rem;
        color: #94a3b8;
        max-width: 650px;
        margin: 0 auto 0.5rem auto;
        font-weight: 300;
        line-height: 1.6;
    }

    /* Movie Spotlight Card */
    .spotlight-card {
        background: rgba(30, 41, 59, 0.5);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
    }

    .spotlight-header {
        font-size: 1.6rem;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 0.4rem;
    }

    .spotlight-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        align-items: center;
        margin-bottom: 1rem;
        color: #cbd5e1;
        font-size: 0.95rem;
    }

    .badge {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .badge-rating {
        background: rgba(245, 158, 11, 0.2);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.4);
    }

    .badge-year {
        background: rgba(148, 163, 184, 0.15);
        color: #e2e8f0;
        border: 1px solid rgba(148, 163, 184, 0.3);
    }

    .badge-genre {
        background: rgba(168, 85, 247, 0.15);
        color: #c084fc;
        border: 1px solid rgba(168, 85, 247, 0.3);
    }

    /* Recommendation Movie Card */
    .movie-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 1.5rem;
    }

    .movie-card:hover {
        transform: translateY(-6px);
        border-color: rgba(168, 85, 247, 0.4);
        box-shadow: 0 16px 32px -8px rgba(168, 85, 247, 0.25);
    }

    .genre-chip {
        font-size: 0.72rem;
        padding: 0.15rem 0.45rem;
        background: rgba(255, 255, 255, 0.06);
        border-radius: 4px;
        color: #cbd5e1;
    }

    /* Streamlit Search Bar & Selectbox Styling */
    [data-testid="stSelectbox"] label,
    [data-testid="stSelectbox"] label p {
        color: #f1f5f9 !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em;
        margin-bottom: 0.4rem;
    }

    /* Container */
    [data-testid="stSelectbox"] div[data-baseweb="select"],
    .stSelectbox > div > div {
        background-color: rgba(30, 41, 59, 0.95) !important;
        border: 1.5px solid rgba(168, 85, 247, 0.5) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3) !important;
        transition: all 0.2s ease-in-out !important;
    }

    [data-testid="stSelectbox"] div[data-baseweb="select"]:hover,
    [data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within {
        border-color: #c084fc !important;
        box-shadow: 0 0 0 3px rgba(168, 85, 247, 0.25) !important;
    }

    /* Selected Value and Input Text - Bright & High Contrast */
    [data-testid="stSelectbox"] div[data-baseweb="select"] *,
    [data-testid="stSelectbox"] input,
    [data-testid="stSelectbox"] div[role="combobox"],
    [data-testid="stSelectbox"] span {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
    }

    /* Placeholder text */
    [data-testid="stSelectbox"] input::placeholder {
        color: #cbd5e1 !important;
        -webkit-text-fill-color: #cbd5e1 !important;
    }

    /* Dropdown arrow */
    [data-testid="stSelectbox"] svg {
        fill: #c084fc !important;
    }

    /* Dropdown Popover and Menu Items */
    div[data-baseweb="popover"], div[data-baseweb="menu"], ul[role="listbox"] {
        background-color: #1e293b !important;
        border: 1px solid rgba(168, 85, 247, 0.3) !important;
        border-radius: 10px !important;
    }

    li[role="option"] {
        color: #f8fafc !important;
        font-weight: 500 !important;
    }

    li[role="option"]:hover, li[aria-selected="true"] {
        background-color: rgba(168, 85, 247, 0.35) !important;
        color: #ffffff !important;
    }

    /* Section divider */
    .section-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 1rem;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to fetch posters via TMDB API
@st.cache_data(ttl=3600, show_spinner=False)
def fetch_movie_poster(movie_id, api_key=TMDB_API_KEY):
    if not api_key:
        return None
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"
        resp = requests.get(url, timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            poster_path = data.get("poster_path")
            if poster_path:
                return f"https://image.tmdb.org/t/p/w500{poster_path}"
    except Exception:
        pass
    return None

# Load Model Artifacts
@st.cache_resource(show_spinner=False)
def load_data():
    movies_path = os.path.join("artifacts", "movies.pkl")
    sim_path = os.path.join("artifacts", "similarity.pkl")
    
    if not os.path.exists(movies_path) or not os.path.exists(sim_path):
        return None, None
        
    with open(movies_path, "rb") as f:
        movies = pickle.load(f)
    with open(sim_path, "rb") as f:
        similarity = pickle.load(f)
        
    return movies, similarity

# Recommendation Logic
def get_recommendations(movie_title, movies_df, similarity_matrix, num_recommendations=8):
    try:
        movie_idx = movies_df[movies_df["title"] == movie_title].index[0]
        distances = similarity_matrix[movie_idx]
        
        # Sort by similarity score descending, skip index 0 (self)
        movie_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:num_recommendations+1]
        
        recommendations = []
        for idx, score in movie_list:
            row = movies_df.iloc[idx]
            recommendations.append({
                "movie_id": row["movie_id"],
                "title": row["title"],
                "overview": row.get("overview", ""),
                "rating": row.get("vote_average", 0.0),
                "release_date": str(row.get("release_date", ""))[:4],
                "genres": row.get("display_genres", []),
                "director": row.get("display_director", "Unknown"),
                "cast": row.get("display_cast", []),
                "similarity_score": round(float(score) * 100, 1)
            })
        return recommendations
    except Exception as e:
        st.error(f"Error computing recommendations: {e}")
        return []

# Main Application Header
st.markdown("""
<div class="hero-container">
    <div class="hero-title">Movie Recommender</div>
    <div class="hero-subtitle">
        Select a movie to get recommendations based on genre, cast, director, and plot similarity.
    </div>
</div>
""", unsafe_allow_html=True)

# Load data
movies_df, similarity_matrix = load_data()

if movies_df is None or similarity_matrix is None:
    st.warning("⚠️ Model artifacts not found yet! Please run `python preprocess.py` to generate the similarity matrix and dataset.")
    st.stop()

# Movie Search / Selection
movie_titles = movies_df["title"].values

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = "Avatar" if "Avatar" in movie_titles else movie_titles[0]

default_index = int(movies_df[movies_df["title"] == st.session_state.selected_movie].index[0]) if st.session_state.selected_movie in movie_titles else 0

selected_movie = st.selectbox(
    "Search or Choose a Movie:",
    options=movie_titles,
    index=default_index,
    key="movie_selector"
)

st.session_state.selected_movie = selected_movie

# Selected Movie Spotlight
current_movie_row = movies_df[movies_df["title"] == st.session_state.selected_movie].iloc[0]
current_poster = fetch_movie_poster(current_movie_row["movie_id"], TMDB_API_KEY)

st.markdown("<div class='section-title'>📍 Selected Spotlight</div>", unsafe_allow_html=True)

spotlight_col1, spotlight_col2 = st.columns([1, 4])

with spotlight_col1:
    if current_poster:
        st.image(current_poster, use_container_width=True)
    else:
        st.markdown(f"""
        <div style="aspect-ratio: 2/3; background: #1e293b; border-radius: 12px; display: flex; align-items: center; justify-content: center; text-align: center; padding: 1rem; color: #94a3b8;">
            <div>
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🎞️</div>
                <b>{current_movie_row['title']}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

with spotlight_col2:
    genres_html = "".join([f"<span class='badge badge-genre'>{g}</span> " for g in current_movie_row.get('display_genres', [])])
    year_str = str(current_movie_row.get('release_date', ''))[:4]
    rating_val = current_movie_row.get('vote_average', 0.0)
    
    st.markdown(f"""
    <div class="spotlight-card">
        <div class="spotlight-header">{current_movie_row['title']}</div>
        <div class="spotlight-meta">
            <span class="badge badge-rating">⭐ {rating_val:.1f}/10</span>
            <span class="badge badge-year">📅 {year_str if year_str else 'N/A'}</span>
            {genres_html}
        </div>
        <p style="color: #cbd5e1; line-height: 1.6; font-size: 0.96rem; margin-bottom: 1rem;">
            {current_movie_row.get('overview', 'No overview available.')}
        </p>
        <div style="font-size: 0.9rem; color: #94a3b8;">
            <b>Director:</b> <span style="color: #f1f5f9;">{current_movie_row.get('display_director', 'Unknown')}</span> &nbsp;|&nbsp;
            <b>Top Cast:</b> <span style="color: #f1f5f9;">{', '.join(current_movie_row.get('display_cast', [])[:4])}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Fetch Recommendations
recs = get_recommendations(st.session_state.selected_movie, movies_df, similarity_matrix, NUM_RECOMMENDATIONS)

# Header Row for Recommendations with Optional Synopsis Toggle (Default: False)
header_col1, header_col2 = st.columns([4, 1.2])
with header_col1:
    st.markdown(f"<div class='section-title'>🍿 Top {len(recs)} Recommendations For You</div>", unsafe_allow_html=True)
with header_col2:
    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
    show_synopsis = st.toggle("Show Synopsis", value=False)

# Display recommendations in a clean 4-column responsive grid (2 rows of 4 cards)
cols_per_row = 4

for row_start in range(0, len(recs), cols_per_row):
    batch = recs[row_start : row_start + cols_per_row]
    cols = st.columns(cols_per_row)
    
    for i, rec in enumerate(batch):
        poster_url = fetch_movie_poster(rec["movie_id"], TMDB_API_KEY)
        with cols[i]:
            genres_badges = "".join([f"<span class='genre-chip'>{g}</span>" for g in rec["genres"][:2]])
            
            with st.container():
                if poster_url:
                    st.image(poster_url, use_container_width=True)
                else:
                    st.markdown(f"""
                    <div style="aspect-ratio: 2/3; background: #1e293b; border-radius: 8px; display: flex; align-items: center; justify-content: center; text-align: center; padding: 1rem; color: #94a3b8; margin-bottom: 0.5rem;">
                        <div>
                            <div style="font-size: 2rem;">🎬</div>
                            <div style="font-size: 0.85rem; font-weight: bold; margin-top: 0.4rem;">{rec['title']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style="margin-top: 0.4rem;">
                    <div style="font-weight: 700; font-size: 0.98rem; color: #f8fafc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="{rec['title']}">
                        {rec['title']}
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 0.8rem; color: #94a3b8; margin: 0.3rem 0;">
                        <span style="color: #fbbf24; font-weight: 600;">⭐ {rec['rating']:.1f}</span>
                        <span>{rec['release_date']}</span>
                        <span style="color: #a78bfa; font-weight: 600;">{rec['similarity_score']}% match</span>
                    </div>
                    <div style="display: flex; gap: 0.25rem; flex-wrap: wrap; margin-bottom: 0.4rem;">
                        {genres_badges}
                    </div>
                    <div style="font-size: 0.78rem; color: #94a3b8; margin-bottom: 0.6rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                        <b>Director:</b> {rec['director']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show synopsis only if toggled on (default is False)
                if show_synopsis and rec.get("overview"):
                    with st.expander("📖 Synopsis", expanded=False):
                        st.caption(rec["overview"])
                        st.markdown(f"<div style='font-size:0.76rem; color:#94a3b8;'><b>Cast:</b> {', '.join(rec['cast'][:3])}</div>", unsafe_allow_html=True)
