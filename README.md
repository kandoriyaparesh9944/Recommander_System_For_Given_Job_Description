# Recommander_System_For_Given_Job_Description
from data set recommend or short top 10 person for the job from given budget or from the given skills.

Talent Recommender – Dataslush Assessment

Overview
This repo ingests the provided Excel dataset (Talent Profiles.xlsx), cleans and validates it, then serves AI-powered candidate recommendations for three sample job posts via a Streamlit web app. You can also export the top-10 recommendations for each job to CSV.

Project Layout
- Data/
  - Talent Profiles.xlsx
  - clean/profiles.parquet (generated)
  - .cache/candidate_embeddings.npy (generated)
  - recommendations/ (generated CSVs)
- src/
  - ingestion/load_excel.py
  - transformations/profiles.py
  - validation/schema.py
  - recommendation/
    - engine.py
    - print_recs.py
    - export_csv.py
  - run.py (ETL to Parquet)
- app.py (Streamlit UI)
- requirements.txt

Prerequisites
- Python 3.11+ (tested on Windows 10)
- Internet access (to download embedding model the first time)

Quickstart (Windows PowerShell)
1) Create and activate virtual environment, install deps
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install --upgrade pip
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt

2) Run the ETL (optional)
  .\.venv\Scripts\python.exe src\run.py
This reads Data/Talent Profiles.xlsx, cleans it, and writes Data/clean/profiles.parquet

3) Launch the Streamlit app
  .\.venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.port 8501
Open http://localhost:8501 in your browser.

What the App Shows
- Three tabs corresponding to the three job posts:
  - Video Editor (Asia preferred): Entertainment/Lifestyle & Vlogs, Adobe Premiere Pro, short/long form
  - Producer/Video Editor (NY/US): Entertainment/Education/Food & Cooking, TikTok expertise
  - COO (Education/Productivity): Strategy/Operations focus
- For each job, the app lists the top 10 candidates with similarity and rule-based scores.

Export Top-10 CSVs
To export CSV files with the top 10 candidates for each job under Data/recommendations/:
  .\.venv\Scripts\python.exe src\recommendation\export_csv.py
The script creates three files:
- Data/recommendations/video_editor_asia.csv
- Data/recommendations/imjennim_producer_editor.csv
- Data/recommendations/aliabdaal_coo.csv

Notes
- The first recommendation run will download a small sentence-transformers model (all-MiniLM-L6-v2). Subsequent runs use a cached embedding file at Data/.cache/candidate_embeddings.npy
- If you move the dataset, update the path in app.py and src/run.py (default: Data/Talent Profiles.xlsx)
- Pandera is included for schema definitions; validation is currently non-fatal in the ETL script.

Troubleshooting
- SSL or firewall blocks when downloading models: try a different network or pre-download the model via
  .\.venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
- If Streamlit shows nothing, ensure the URL matches the shown Local URL and the app process is running in the terminal.
