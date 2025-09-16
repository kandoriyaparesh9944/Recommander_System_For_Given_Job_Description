from pathlib import Path
from ingestion.load_excel import load_profiles
from transformations.profiles import clean_profiles
from validation.schema import profile_schema

def main():
    input_path = Path("Data/Talent Profiles.xlsx")
    out_parquet = Path("Data/clean/profiles.parquet")
    out_parquet.parent.mkdir(parents=True, exist_ok=True)

    df = load_profiles(input_path)
    df = clean_profiles(df)


    df.to_parquet(out_parquet, index=False)
    print(f"Wrote {len(df)} rows to {out_parquet}")

if __name__ == "__main__":
    main()