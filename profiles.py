import pandas as pd
import re

def normalize_email(email: str) -> str:
    if not isinstance(email, str): return email
    return email.strip().lower()

def standardize_phone(phone: str) -> str:
    if not isinstance(phone, str): return phone
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 10:
        return f"+1{digits}"
    if len(digits) == 11 and digits.startswith("1"):
        return f"+{digits}"
    return f"+{digits}" if digits else None

def split_name(df: pd.DataFrame) -> pd.DataFrame:
    if "full_name" in df.columns:
        parts = df["full_name"].fillna("").str.strip().str.split(r"\s+", n=1, expand=True)
        if parts.shape[1] == 2:
            df["first_name"] = parts[0]
            df["last_name"] = parts[1]
        else:
            df["first_name"] = parts[0]
            df["last_name"] = ""
    return df

def normalize_skills(df: pd.DataFrame) -> pd.DataFrame:
    if "skills" not in df.columns: return df
    df["skills_list"] = (
        df["skills"]
        .fillna("")
        .astype(str)
        .str.replace(";", ",")
        .str.split(",")
        .apply(lambda lst: sorted({s.strip().lower() for s in lst if s.strip()}))
    )
    return df

def clean_profiles(df: pd.DataFrame) -> pd.DataFrame:
    if "email" in df.columns:
        df["email"] = df["email"].apply(normalize_email)
    if "phone" in df.columns:
        df["phone"] = df["phone"].apply(standardize_phone)
    if "location" in df.columns:
        df["location"] = df["location"].astype(str).str.strip()
    if "years_experience" in df.columns:
        df["years_experience"] = pd.to_numeric(df["years_experience"], errors="coerce").fillna(0.0)
    df = split_name(df)
    df = normalize_skills(df)
    # Dedupe: prefer latest last_updated, then max years_experience
    subset = ["email", "full_name"] if "email" in df.columns else ["id"]
    if all(col in df.columns for col in subset):
        sort_cols = []
        if "last_updated" in df.columns: sort_cols.append("last_updated")
        if "years_experience" in df.columns: sort_cols.append("years_experience")
        df = df.sort_values(by=sort_cols, ascending=False) if sort_cols else df
        df = df.drop_duplicates(subset=subset, keep="first")
    return df.reset_index(drop=True)