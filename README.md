# Movie Recommender

A content-based movie recommender web application built with **Python**, **Scikit-learn**, and **Streamlit**. Powered by vector space modeling and cosine similarity on the TMDB 5000 movies dataset, the app delivers accurate recommendations along with movie posters fetched in real time via the TMDB API.

---

## Features

- **Content-Based Filtering**: Recommendations are generated based on plot keywords, genres, top cast members, directors, and overviews using `CountVectorizer` and `cosine_similarity`.
- **Minimalist & Responsive UI**: Clean dark-mode interface with a spotlight banner for the selected film and a responsive grid displaying the top 8 recommendations.
- **Dynamic Poster Fetching**: High-resolution movie posters retrieved in real-time from the TMDB API.
- **Rich Movie Metadata**: View ratings, release year, genre tags, director, cast, and match percentages.
- **Optional Synopsis Toggle**: Expandable overview and credits on recommendation cards without cluttering the interface by default.
- **Fast & Cached**: Model artifacts and API calls are cached via Streamlit's caching mechanism for instant response times.

---

## Project Structure

```text
movie-recommender-system/
├── artifacts/                  # Generated model artifacts
│   ├── movies.pkl              # Cleaned movies metadata DataFrame
│   ├── movie_dict.pkl          # Serialized movie dictionary
│   └── similarity.pkl          # Cosine similarity matrix (~46 MB, git-ignored)
├── data/                       # Dataset folder (git-ignored)
│   ├── tmdb_5000_credits.csv   # Credits dataset (cast and crew)
│   └── tmdb_5000_movies.csv    # Movies dataset (metadata and overviews)
├── .gitignore                  # Git ignore rules for environments and datasets
├── app.py                      # Streamlit web application
├── preprocess.py               # Data cleaning, stemming, and model generation pipeline
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## How It Works

1. **Data Cleaning & Feature Extraction**:
   - `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` are merged on movie title.
   - Essential metadata is parsed: genres, keywords, the top 3 cast members, and the director.
   - Spaces between words in names and genres are collapsed (e.g., `Sam Worthington` &rarr; `SamWorthington`) to treat each entity as a distinct token.
   
2. **Text Processing & Vectorization**:
   - Overviews, genres, keywords, cast, and directors are concatenated into a unified `tags` column.
   - Words are stemmed using NLTK's `PorterStemmer` (e.g., `actions`, `acting` &rarr; `action`).
   - Tags are converted into a 5,000-dimensional bag-of-words representation using `CountVectorizer(max_features=5000, stop_words='english')`.

3. **Similarity Computation**:
   - Cosine distances are calculated between all movie vectors using `scikit-learn`'s `cosine_similarity`.
   - The resulting matrix and cleaned dataset are exported to `artifacts/` for quick retrieval.

---

## Getting Started

### 1. Prerequisites

Ensure you have **Python 3.10+** installed on your system.

### 2. Clone the Repository

```bash
git clone https://github.com/HassanKamran-Dev/movie-recommender-system.git
cd movie-recommender-system
```

### 3. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Add Dataset Files

Download the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) from Kaggle and place the two CSV files inside the `data/` folder:
- `data/tmdb_5000_movies.csv`
- `data/tmdb_5000_credits.csv`

### 6. Run Preprocessing

Generate the model artifacts and similarity matrix:

```bash
python preprocess.py
```

*This step creates `movies.pkl`, `movie_dict.pkl`, and `similarity.pkl` inside the `artifacts/` directory.*

### 7. Launch the Web Application

```bash
streamlit run app.py
```

The application will open automatically in your browser at `http://localhost:8501`.

---

## TMDB API Configuration (Optional)

The application includes a public demo key to fetch movie posters out of the box. To use your own personal TMDB API key:

1. Register for a free account at [themoviedb.org](https://www.themoviedb.org/signup).
2. Generate an API key under **Settings &rarr; API**.
3. Set your API key as an environment variable:
   ```bash
   # Windows (PowerShell)
   $env:TMDB_API_KEY="your_api_key_here"

   # Linux / macOS
   export TMDB_API_KEY="your_api_key_here"
   ```

---

## Built With

- [Streamlit](https://streamlit.io/) &ndash; Interactive web application framework
- [Pandas](https://pandas.pydata.org/) &ndash; Data manipulation and transformation
- [NumPy](https://numpy.org/) &ndash; High-performance numerical computing
- [Scikit-learn](https://scikit-learn.org/) &ndash; Feature extraction (`CountVectorizer`) and similarity metrics (`cosine_similarity`)
- [NLTK](https://www.nltk.org/) &ndash; Natural Language Toolkit for stemming (`PorterStemmer`)
- [TMDB API](https://www.themoviedb.org/documentation/api) &ndash; Movie posters and media assets

---

Live Demo: https://movie-recommender-system-dbmooqv229nvbd33r9tkuh.streamlit.app/

---

## License

This project is open source and available under the [MIT License](LICENSE).
