"""
02_clean_combine.py
-------------------
Combines and cleans raw player-season CSV files scraped from worldfootball.net.

Steps
-----
1. Read all CSV files from data/raw/
2. Standardise team names (handles OCR/formatting inconsistencies in source data)
3. Assign consistent team IDs
4. Parse season year from string format
5. Generate unique player-team identifiers
6. Remove duplicates and flag missing values
7. Export clean panel dataset to data/clean/combined_cleaned.csv

Project: Labour and Sports Economics — University of Sussex
         with Prof. Barry Reilly
Author:  Gabriela Villalba (g.villalba-marecos@sussex.ac.uk)

Usage:
    python 02_clean_combine.py
    (run after 01_scrape.py)

Output:
    data/clean/combined_cleaned.csv  — player-season panel, ready for Stata
"""

import os
import pandas as pd
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────

RAW_DIR   = Path("data/raw")
CLEAN_DIR = Path("data/clean")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = CLEAN_DIR / "combined_cleaned.csv"

# Columns to drop from raw data (cards/substitutions not used in main analysis)
COLS_TO_DROP = ["Substitutions", "Replacements", "YellowCard", "SecondYellow", "RedCard"]


# ── Team name standardisation ─────────────────────────────────────────────────
# Source data contains minor spelling variants due to encoding or manual entry.
# All names are mapped to a single canonical form before ID assignment.

TEAM_NAME_CORRECTIONS = {
    "FC CARL ZEIZZ JENA"        : "FC CARL ZEISS JENA",
    "FSC ZWICKAU"               : "FSV ZWICKAU",
    "1.FC MAGDEBURG"            : "FC MAGDEBURG",
    "1. FC MAGDEBURG"           : "FC MAGDEBURG",
    "ROSS WEISS ERFURT"         : "ROT WEISS ERFURT",
    "1.FC FRANKFURT (ODER)"     : "1. FC FRANKFURT (ODER)",
    "1. FC FRANFURT (ODER)"     : "1. FC FRANKFURT (ODER)",
    "1.FC FRANFURT (ODER)"      : "1. FC FRANKFURT (ODER)",
    "FC FRANFURT (ODER)"        : "1. FC FRANKFURT (ODER)",
    "FC FRANKFURT (ODER)"       : "1. FC FRANKFURT (ODER)",
    "STAHL EISENHUTTENSTADT"    : "STAHL EISENHÜTTENSTADT",
    "STAHL EISENHUETTENSTADT"   : "STAHL EISENHÜTTENSTADT",
    "BGS STAHL BRANDENBURG"     : "BSG STAHL BRANDENBURG",
}

# Canonical team → numeric ID mapping
TEAM_IDS = {
    "FC CARL ZEISS JENA"        : 1,
    "DYNAMO DRESDEN"            : 2,
    "FC MAGDEBURG"              : 3,
    "BFC DYNAMO"                : 4,
    "FSV ZWICKAU"               : 5,
    "FC LOK LEIPZIG"            : 6,
    "HANSA ROSTOCK"             : 8,
    "HALLESCHER FC"             : 9,
    "1. FC FRANKFURT (ODER)"    : 10,
    "ERZGEBIRGE AUE"            : 11,
    "BSG STAHL BRANDENBURG"     : 12,
    "CHEMNITZER FC"             : 13,
    "STAHL EISENHÜTTENSTADT"    : 14,
    "BSG STAHL RIESA"           : 15,
    "SG SACHSEN LEIPZIG"        : 16,
    "ROT WEISS ERFURT"          : 17,
    "1. FC UNION BERLIN"        : 18,
    "FC POMMERN STRALSUND"      : 19,
    "ENERGIE COTTBUS"           : 20,
    "FSV CHEMIE BOHLEN"         : 21,
    "BSG WISMUT GERA"           : 22,
    "SV MERSEBURG 99"           : 23,
    "1. SV SUHL 1906"           : 24,
    "BISCHOFSWERDAER FV"        : 25,
    "FSV BOEHLEN"               : 26,
}


# ── Helper functions ──────────────────────────────────────────────────────────

def standardise_team_name(name: str) -> str:
    """Uppercase, strip whitespace, remove leading digits (e.g. '1. '), then correct."""
    import re
    name = re.sub(r"^\d+\.\s*", "", str(name)).upper().strip()
    return TEAM_NAME_CORRECTIONS.get(name, name)


def parse_season_year(season_str: str) -> int | None:
    """
    Extract end-year of season from strings like '1969/70' → 1970.
    Two-digit suffix assumed to be 1900s.
    """
    try:
        suffix = season_str.strip()[-2:]
        return int(suffix) + 1900
    except (ValueError, IndexError):
        return None


def load_raw_files(raw_dir: Path) -> pd.DataFrame:
    """Read all CSVs from raw_dir and return a single concatenated DataFrame."""
    frames = []
    for filepath in sorted(raw_dir.glob("*.csv")):
        try:
            df = pd.read_csv(filepath)
            df.drop(columns=COLS_TO_DROP, errors="ignore", inplace=True)
            if {"Name", "Season", "Team"}.issubset(df.columns):
                frames.append(df)
            else:
                print(f"  [WARN] Missing expected columns — skipping {filepath.name}")
        except Exception as e:
            print(f"  [ERROR] Could not read {filepath.name}: {e}")

    if not frames:
        raise FileNotFoundError(f"No valid CSV files found in {raw_dir}")

    combined = pd.concat(frames, ignore_index=True)
    print(f"  Loaded {len(frames)} file(s) → {len(combined):,} raw rows")
    return combined


# ── Main pipeline ─────────────────────────────────────────────────────────────

def main():
    print("=== Step 1: Load raw files ===")
    df = load_raw_files(RAW_DIR)

    print("\n=== Step 2: Standardise team names ===")
    df["Team"] = df["Team"].apply(standardise_team_name)

    print("\n=== Step 3: Assign team IDs ===")
    df["team_id"] = df["Team"].map(TEAM_IDS)
    unmatched = df[df["team_id"].isna()]["Team"].unique()
    if len(unmatched) > 0:
        print(f"  [WARN] {len(unmatched)} team name(s) without ID — will be dropped:")
        for t in unmatched:
            print(f"         '{t}'")
    df = df.dropna(subset=["team_id"])
    df["team_id"] = df["team_id"].astype(int)

    print("\n=== Step 4: Parse season year ===")
    df["season_year"] = df["Season"].apply(parse_season_year)
    df = df.dropna(subset=["season_year"])
    df["season_year"] = df["season_year"].astype(int)

    print("\n=== Step 5: Normalise player names ===")
    df["Name"]       = df["Name"].fillna("Unknown")
    df["name_clean"] = df["Name"].str.lower().str.strip()

    print("\n=== Step 6: Generate unique player-team ID ===")
    df["unique_id"] = pd.factorize(df["name_clean"] + "_" + df["team_id"].astype(str))[0]

    print("\n=== Step 7: Remove duplicates ===")
    n_before = len(df)
    df = df.drop_duplicates()
    df = df.drop_duplicates(subset=["season_year", "team_id", "name_clean"], keep="first")
    n_dropped = n_before - len(df)
    print(f"  Dropped {n_dropped} duplicate rows → {len(df):,} rows remaining")

    print("\n=== Step 8: Reorder and export ===")
    df = df[["season_year", "team_id", "Team", "unique_id", "Name", "name_clean",
             "Minutes", "Appearances", "Starting11", "Goals"]]
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print(f"  [OK] Clean data saved → {OUTPUT_FILE}")
    print(f"\nFinal dataset: {len(df):,} player-season observations, "
          f"{df['team_id'].nunique()} teams, "
          f"{df['season_year'].nunique()} seasons")


if __name__ == "__main__":
    main()
