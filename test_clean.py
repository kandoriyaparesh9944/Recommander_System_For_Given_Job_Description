import pandas as pd
from transformations.profiles import clean_profiles

def test_email_normalization_and_dedupe():
    df = pd.DataFrame([
        {"full_name":"Ada Lovelace","email":"Ada@EXAMPLE.com","years_experience":5},
        {"full_name":"Ada Lovelace","email":"ada@example.com","years_experience":6},
    ])
    out = clean_profiles(df)
    assert len(out) == 1
    assert out.iloc[0]["email"] == "ada@example.com"
    assert out.iloc[0]["years_experience"] == 6