# research-code-samples

Code samples from my research work, demonstrating reproducible data pipelines in Python and Stata.

**Gabriela Villalba** | PhD Candidate in Economics, University of Sussex
`g.villalba-marecos@sussex.ac.uk`

---

## Repository structure

```
research-code-samples/
├── python/
│   ├── 01_scrape.py          # Web scraping pipeline
│   └── 02_clean_combine.py   # Data cleaning and panel construction
├── stata/
│   └── 03_data_check.do      # Quality checks and import to .dta
└── data/
    ├── raw/                  # Output of 01_scrape.py (gitignored)
    └── clean/                # Output of 02_clean_combine.py (gitignored)
```

---

## Project context

These scripts were developed as part of a **labour and sports economics project** at the University of Sussex (with Prof. Barry Reilly). The goal was to construct a longitudinal player-level panel dataset for the **GDR Oberliga** (East German top football division, 1969–1991) from an online source with no public API.

The pipeline addresses common challenges in administrative and web-sourced data:
- inconsistent team name encoding across seasons
- duplicate records from multiple scraping passes
- player identification across teams and seasons without a clean unique key

This kind of pipeline — scraping, standardising, linking, and quality-checking — is directly transferable to survey and administrative microdata contexts in development economics.

---

## Scripts

### `01_scrape.py` — Web scraping

Collects player-season statistics from [worldfootball.net](https://www.worldfootball.net) using `requests` and `BeautifulSoup`. Each team-season is saved as a separate CSV.

Key features:
- Modular function with explicit error handling per team-season
- Polite rate limiting (configurable delay between requests)
- Standardised output schema regardless of source formatting

### `02_clean_combine.py` — Cleaning and panel construction

Reads all raw CSVs, standardises team names (handling ~15 OCR/encoding variants), assigns consistent numeric IDs, parses season years, generates player identifiers, removes duplicates, and exports a clean panel.

Key features:
- All name corrections documented explicitly in a dictionary
- Deduplication at two levels: exact rows and key-variable level
- Warnings printed for unmatched entities (facilitates iterative correction)
- Clean separation of raw and processed data

### `03_data_check.do` — Stata quality checks

Imports the clean CSV, labels variables, and runs a systematic set of quality checks: duplicate detection, panel balance verification (14 teams per season), missing value audit, and implausible value flags.

Key features:
- Single global path block — only thing to edit before running
- Reproducible: `clear all`, `set more off`, explicit `version`
- Checks are documented with inline comments explaining what each is testing

---

## How to run

### Requirements

**Python** (≥ 3.10):
```bash
pip install requests beautifulsoup4 pandas
```

**Stata**: version 15 or later. Update `global root` in `03_data_check.do` before running.

### Execution order

```bash
# 1. Scrape raw data
python python/01_scrape.py

# 2. Clean and combine
python python/02_clean_combine.py

# 3. Quality checks and Stata import
# Open stata/03_data_check.do, set global root, then run in Stata
```

---

## Notes

- `data/raw/` and `data/clean/` are excluded from version control (see `.gitignore`).
- To extend the scraper to additional teams and seasons, add entries to the `TEAM_URLS` list in `01_scrape.py`.
- The team name correction dictionary in `02_clean_combine.py` is the main place to add new variants as they are discovered.
