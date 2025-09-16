import pandas as pd
from pathlib import Path

def load_profiles(path: str | Path, sheet: int | str = 0) -> pd.DataFrame:
    dtype_map = {"id": "Int64", "years_experience": "float"}
    parse_dates = ["last_updated"]
    df = pd.read_excel(path, sheet_name=sheet, dtype=dtype_map)
    for col in parse_dates:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df