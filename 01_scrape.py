"""
01_scrape.py
------------
Web scraper for player-level football statistics from worldfootball.net.

Data source: GDR Oberliga (East German top football division), seasons 1969–1991.
Each observation is a player-season-team record with appearance and performance data.

Project: Labour and Sports Economics — University of Sussex
         with Prof. Barry Reilly
Author:  Gabriela Villalba (g.villalba-marecos@sussex.ac.uk)

Usage:
    python 01_scrape.py

Output:
    Raw CSV files saved to data/raw/, one file per team-season combination.
    Filename convention: {Team_Name}_{Season}.csv
"""

import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path

# ── Configuration ─────────────────────────────────────────────────────────────

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Column names matching the table structure on worldfootball.net
COLUMN_NAMES = [
    "Name", "Minutes", "Appearances", "Starting11", "Substitutions",
    "Replacements", "Goals", "YellowCard", "SecondYellow", "RedCard"
]

# Polite delay between requests (seconds) — avoids overloading the server
REQUEST_DELAY = 1.5


# ── Scraping function ─────────────────────────────────────────────────────────

def scrape_team_season(url: str, team_name: str, season: str) -> pd.DataFrame | None:
    """
    Scrape player statistics for a single team-season from worldfootball.net.

    Parameters
    ----------
    url       : Full URL of the team-season performance page.
    team_name : Human-readable team name (used for labelling and filename).
    season    : Season string in 'YYYY/YY' format (e.g. '1969/70').

    Returns
    -------
    pd.DataFrame with one row per player, or None if the page could not be scraped.
    """
    response = requests.get(url, timeout=10)

    if response.status_code != 200:
        print(f"  [WARN] HTTP {response.status_code} — skipping {team_name} ({season})")
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.find("table", {"class": "standard_tabelle"})

    if table is None:
        print(f"  [WARN] Table not found — skipping {team_name} ({season})")
        return None

    rows = table.find_all("tr")
    data = []

    for row in rows[1:]:  # skip header row
        cols = row.find_all("td")
        # Normalise: remove apostrophes (e.g. in minutes "45'") and dashes
        row_data = [col.text.strip().replace("'", "").replace("-", "") for col in cols]
        if len(row_data) == len(COLUMN_NAMES):
            data.append(row_data)

    if not data:
        print(f"  [WARN] No data rows parsed — skipping {team_name} ({season})")
        return None

    df = pd.DataFrame(data, columns=COLUMN_NAMES)
    df["Team"]   = team_name
    df["Season"] = season

    return df


def save_team_season(df: pd.DataFrame, team_name: str, season: str) -> None:
    """Save a team-season DataFrame to data/raw/ as a CSV file."""
    safe_name   = team_name.replace(" ", "_")
    safe_season = season.replace("/", "-")
    filepath    = RAW_DIR / f"{safe_name}_{safe_season}.csv"
    df.to_csv(filepath, index=False, encoding="utf-8")
    print(f"  [OK]   Saved → {filepath}  ({len(df)} players)")


# ── Team-season URLs ──────────────────────────────────────────────────────────
# Format: (url, team_name, season)
# Extend this list to cover additional teams and seasons.

TEAM_URLS = [
    (
        "https://www.worldfootball.net/team_performance/1-fc-magdeburg/gdr-oberliga-1969-1970/",
        "1. FC Magdeburg",
        "1969/70"
    ),
    # Add further entries here, e.g.:
    # ("https://www.worldfootball.net/...", "Dynamo Dresden", "1970/71"),
]


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print(f"Scraping {len(TEAM_URLS)} team-season(s)...\n")

    for url, team_name, season in TEAM_URLS:
        print(f"→ {team_name} ({season})")
        df = scrape_team_season(url, team_name, season)
        if df is not None:
            save_team_season(df, team_name, season)
        time.sleep(REQUEST_DELAY)  # polite delay

    print("\nDone.")


if __name__ == "__main__":
    main()
