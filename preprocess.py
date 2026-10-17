import os
import ast
import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.stem.porter import PorterStemmer

def safe_literal_eval(val):
    if pd.isna(val):
        return []
    try:
        return ast.literal_eval(val)
    except Exception:
        return []

def extract_names(text):
    data = safe_literal_eval(text)
    return [item['name'] for item in data if 'name' in item]

def extract_cast(text, limit=3):
    data = safe_literal_eval(text)
    return [item['name'] for item in data[:limit] if 'name' in item]

def extract_director(text):
    data = safe_literal_eval(text)
    directors = [item['name'] for item in data if item.get('job') == 'Director']
    return directors[:1]

def collapse(words):
    """Remove spaces between characters in names/genres to create single tokens."""
    return [str(w).replace(" ", "") for w in words]

def preprocess():
    print("Loading datasets...")
    movies_path = os.path.join("data", "tmdb_5000_movies.csv")
    credits_path = os.path.join("data", "tmdb_5000_credits.csv")

    movies = pd.read_csv(movies_path)
    credits = pd.read_csv(credits_path)

    print(f"Movies shape: {movies.shape}, Credits shape: {credits.shape}")

    # Merge on title
    df = movies.merge(credits, on="title")
    print(f"Merged dataset shape: {df.shape}")

    # Retain useful features for modeling and display
    # Features needed: movie_id, title, overview, genres, keywords, cast, crew, vote_average, release_date
    keep_cols = [
        "movie_id", "title", "overview", "genres", "keywords",
        "cast", "crew", "vote_average", "release_date"
    ]
    df = df[keep_cols].copy()

    # Drop null overview rows and duplicates
    df.dropna(subset=["overview", "title"], inplace=True)
    df.drop_duplicates(subset=["movie_id"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    print(f"Dataset after cleaning: {len(df)} movies")

    # Extract clean categorical lists for display
    df["display_genres"] = df["genres"].apply(extract_names)
    df["display_cast"] = df["cast"].apply(lambda x: extract_cast(x, limit=4))
    df["display_director"] = df["crew"].apply(lambda x: extract_director(x)[0] if extract_director(x) else "Unknown")

    # Parse and collapse for vectorization
    genres_tokens = df["genres"].apply(extract_names).apply(collapse)
    keywords_tokens = df["keywords"].apply(extract_names).apply(collapse)
    cast_tokens = df["cast"].apply(lambda x: collapse(extract_cast(x, limit=3)))
    director_tokens = df["crew"].apply(lambda x: collapse(extract_director(x)))
    overview_tokens = df["overview"].apply(lambda x: str(x).split())

    # Build tags
    df["tags_list"] = overview_tokens + genres_tokens + keywords_tokens + cast_tokens + director_tokens
    df["tags"] = df["tags_list"].apply(lambda x: " ".join(x).lower())

    # Stemming
    print("Applying stemming...")
    ps = PorterStemmer()

    def stem(text):
        return " ".join([ps.stem(word) for word in text.split()])

    df["tags"] = df["tags"].apply(stem)

    # Vectorization
    print("Vectorizing tags with CountVectorizer...")
    cv = CountVectorizer(max_features=5000, stop_words="english")
    vectors = cv.fit_transform(df["tags"]).toarray()

    print(f"Vectors shape: {vectors.shape}")

    # Cosine Similarity
    print("Calculating cosine similarity matrix...")
    similarity = cosine_similarity(vectors).astype(np.float16)

    # Prepare export dataframe (clean & lightweight for UI)
    export_df = df[[
        "movie_id", "title", "overview", "vote_average",
        "release_date", "display_genres", "display_cast", "display_director"
    ]].copy()

    os.makedirs("artifacts", exist_ok=True)

    movies_pkl_path = os.path.join("artifacts", "movies.pkl")
    movie_dict_pkl_path = os.path.join("artifacts", "movie_dict.pkl")
    similarity_pkl_path = os.path.join("artifacts", "similarity.pkl")

    print(f"Saving {movies_pkl_path}...")
    with open(movies_pkl_path, "wb") as f:
        pickle.dump(export_df, f)

    print(f"Saving {movie_dict_pkl_path}...")
    with open(movie_dict_pkl_path, "wb") as f:
        pickle.dump(export_df.to_dict(orient="records"), f)

    print(f"Saving {similarity_pkl_path}...")
    with open(similarity_pkl_path, "wb") as f:
        pickle.dump(similarity, f)

    print("Preprocessing completed successfully!")

if __name__ == "__main__":
    preprocess()
