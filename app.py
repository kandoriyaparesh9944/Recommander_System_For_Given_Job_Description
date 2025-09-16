import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src.ingestion.load_excel import load_profiles
from src.transformations.profiles import clean_profiles
from src.recommendation.engine import JobSpec, top_n_candidates


st.set_page_config(page_title="Talent Recommender", layout="wide")
st.title("Talent Recommender Demo")

DATA_PATH = Path("Data/Talent Profiles.xlsx")
EMB_CACHE = Path("Data/.cache/candidate_embeddings.npy")

@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    df = load_profiles(DATA_PATH)
    return clean_profiles(df)

df = load_data()
st.caption(f"Loaded {len(df)} profiles")

jobs = {
    "Channel UCi2qHfRMVEI_yHH90gZBevQ - Video Editor": JobSpec(
        title="Video Editor (Adobe Premiere Pro)",
        description=(
            "Edit content for Entertainment/Lifestyle & Vlogs. Short and long form. "
            "Open to all locations, historically hires in Asia."
        ),
        required_skills=["Splice & Dice", "Rough Cut & Sequencing", "2D Animation"],
        preferred_locations=["asia"],
        categories=["Entertainment", "Lifestyle & Vlogs"],
    ),
    "imjennim - Producer/Video Editor": JobSpec(
        title="Producer / Video Editor (NY preferred or US remote)",
        description=(
            "Entertainment/Education/Food & Cooking. Deep experience in TikTok. "
            "Female preferred (not required)."
        ),
        required_skills=["Storyboarding", "Sound Designing", "Rough Cut & Sequencing", "Filming"],
        preferred_locations=["new york", "united states", "us", "usa"],
        categories=["Entertainment", "Education", "Food & Cooking"],
    ),
    "Ali Abdaal - Chief Operating Officer": JobSpec(
        title="Chief Operating Officer",
        description=(
            "Run channel in productivity. Welcome Strategy & Consulting, Biz Ops/Dev. "
            "High energy and passion for educational content. Budget open."
        ),
        required_skills=["Strategy", "Operations", "Project management", "Growth & Strategy"],
        preferred_locations=[],
        categories=["Education"],
    ),
}

tab_names = list(jobs.keys())
tabs = st.tabs(tab_names)

for i, tab in enumerate(tabs):
    with tab:
        job = jobs[tab_names[i]]
        st.subheader(tab_names[i])
        st.write("Required skills:", ", ".join(job.required_skills))
        if job.categories:
            st.write("Categories:", ", ".join(job.categories))

        with st.spinner("Scoring candidates..."):
            recs = top_n_candidates(df, job, n=10, cached_embeddings_path=EMB_CACHE)
        st.dataframe(recs, use_container_width=True)


