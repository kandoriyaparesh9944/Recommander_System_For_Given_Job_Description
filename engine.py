from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None  # type: ignore


@dataclass
class JobSpec:
    title: str
    description: str
    required_skills: List[str]
    preferred_locations: Optional[List[str]] = None
    categories: Optional[List[str]] = None


def _combine_candidate_text(row: pd.Series) -> str:
    parts: List[str] = []
    for col in [
        "full_name",
        "Profile Description",
        "Job Types",
        "Skills",
        "Software",
        "Content Verticals",
        "Creative Styles",
        "Platforms",
        "Past Creators",
    ]:
        if col in row and pd.notna(row[col]):
            parts.append(str(row[col]))
    return " \n ".join(parts)


def _text_for_job(job: JobSpec) -> str:
    blocks = [job.title, job.description]
    if job.required_skills:
        blocks.append("Required skills: " + ", ".join(job.required_skills))
    if job.categories:
        blocks.append("Categories: " + ", ".join(job.categories))
    if job.preferred_locations:
        blocks.append("Preferred locations: " + ", ".join(job.preferred_locations))
    return " \n ".join(blocks)


def _ensure_model(model_name: str = "all-MiniLM-L6-v2"):
    if SentenceTransformer is None:
        raise RuntimeError("sentence-transformers not installed")
    return SentenceTransformer(model_name)


def embed_texts(texts: List[str], model_name: str = "all-MiniLM-L6-v2") -> np.ndarray:
    model = _ensure_model(model_name)
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.array(embeddings, dtype=np.float32)


def score_candidates(
    df: pd.DataFrame,
    job: JobSpec,
    candidate_text_col: str = "_combined_text",
    cached_embeddings_path: Optional[Path] = None,
    model_name: str = "all-MiniLM-L6-v2",
) -> pd.DataFrame:
    work_df = df.copy()

    # Ensure combined text present
    if candidate_text_col not in work_df.columns:
        work_df[candidate_text_col] = work_df.apply(_combine_candidate_text, axis=1)

    # Embeddings for candidates
    cand_texts = work_df[candidate_text_col].fillna("").astype(str).tolist()

    cand_emb: Optional[np.ndarray] = None
    if cached_embeddings_path and Path(cached_embeddings_path).exists():
        try:
            cand_emb = np.load(cached_embeddings_path)
        except Exception:
            cand_emb = None

    if cand_emb is None or (cand_emb is not None and len(cand_emb) != len(cand_texts)):
        cand_emb = embed_texts(cand_texts, model_name=model_name)
        if cached_embeddings_path:
            Path(cached_embeddings_path).parent.mkdir(parents=True, exist_ok=True)
            np.save(cached_embeddings_path, cand_emb)

    # Job embedding
    job_text = _text_for_job(job)
    job_emb = embed_texts([job_text], model_name=model_name)[0]

    # Cosine similarity
    sim = cosine_similarity(cand_emb, job_emb.reshape(1, -1)).reshape(-1)
    work_df["emb_sim"] = sim

    # Light rule-based bonuses
    def to_set(val: Any) -> set:
        if pd.isna(val):
            return set()
        if isinstance(val, list):
            return {str(x).strip().lower() for x in val}
        return {s.strip().lower() for s in str(val).split(",") if s.strip()}

    req_sk = {s.strip().lower() for s in job.required_skills}
    cat_set = set(x.lower() for x in (job.categories or []))
    loc_set = set(x.lower() for x in (job.preferred_locations or []))

    bonuses: List[float] = []
    for _, row in work_df.iterrows():
        score = 0.0
        cand_skills = to_set(row.get("Skills")) | to_set(row.get("skills"))
        cand_cats = to_set(row.get("Content Verticals"))
        cand_loc = {str(row.get("Country", "")).strip().lower(), str(row.get("City", "")).strip().lower()}

        # Skills coverage
        if req_sk:
            overlap = len(req_sk & cand_skills) / max(1, len(req_sk))
            score += 0.2 * overlap

        # Category alignment
        if cat_set:
            overlap_c = len(cat_set & cand_cats) / max(1, len(cat_set))
            score += 0.1 * overlap_c

        # Location preference
        if loc_set:
            score += 0.05 if (loc_set & cand_loc) else 0.0

        bonuses.append(score)

    work_df["rule_bonus"] = bonuses
    work_df["rec_score"] = work_df["emb_sim"] + work_df["rule_bonus"]
    return work_df


def top_n_candidates(df: pd.DataFrame, job: JobSpec, n: int = 10, cached_embeddings_path: Optional[Path] = None) -> pd.DataFrame:
    scored = score_candidates(df, job, cached_embeddings_path=cached_embeddings_path)
    cols = [c for c in [
        "First Name", "Last Name", "full_name", "Profile Description", "City", "Country",
        "Job Types", "Skills", "Software", "Content Verticals", "Creative Styles", "Platforms",
        "Monthly Rate", "Hourly Rate", "# of Views by Creators",
        "emb_sim", "rule_bonus", "rec_score"
    ] if c in scored.columns]
    return scored.sort_values("rec_score", ascending=False).head(n)[cols]


