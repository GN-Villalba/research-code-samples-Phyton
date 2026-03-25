/*******************************************************************************
* 03_data_check.do
* ─────────────────────────────────────────────────────────────────────────────
* Data quality checks for the GDR Oberliga player-season panel.
*
* Runs after the Python cleaning pipeline (02_clean_combine.py).
* Imports the clean CSV, performs quality diagnostics, and saves a .dta file
* ready for analysis.
*
* Checks:
*   1. Duplicate records
*   2. Panel consistency (expected 14 teams per season)
*   3. Missing values
*   4. Implausible values (zero minutes, missing starts)
*   5. Summary statistics and season-level counts
*
* Project : Labour and Sports Economics — University of Sussex
*           with Prof. Barry Reilly
* Author  : Gabriela Villalba (g.villalba-marecos@sussex.ac.uk)
* Updated : March 2026
*******************************************************************************/

clear all
set more off
version 17

*──────────────────────────────────────────────────────────────────────────────
* 0. Paths  (edit only this block)
*──────────────────────────────────────────────────────────────────────────────

* Set your project root — update before running
global root "[INSERT YOUR PROJECT ROOT PATH HERE]"
* e.g.  global root "/Users/yourname/projects/oberliga-football"

global clean_dir  "$root/data/clean"
global output_dir "$root/data/clean"

*──────────────────────────────────────────────────────────────────────────────
* 1. Import
*──────────────────────────────────────────────────────────────────────────────

import delimited "$clean_dir/combined_cleaned.csv", clear

* Reorder for readability
order season_year team_id team unique_id name name_clean

* Convert numeric fields that may have been read as strings
foreach var of varlist minutes appearances starting11 goals {
    destring `var', replace force
}

* Label key variables
label var season_year  "Season end year"
label var team_id      "Numeric team identifier"
label var team         "Team name (canonical)"
label var unique_id    "Player-team unique identifier"
label var name         "Player name (raw)"
label var name_clean   "Player name (normalised, lower case)"
label var minutes      "Total minutes played"
label var appearances  "Total appearances"
label var starting11   "Appearances in starting 11"
label var goals        "Goals scored"

*──────────────────────────────────────────────────────────────────────────────
* 2. Check for duplicates
*──────────────────────────────────────────────────────────────────────────────

duplicates report season_year team_id unique_id name_clean
duplicates list  season_year team_id unique_id name_clean

*──────────────────────────────────────────────────────────────────────────────
* 3. Panel consistency — expect 14 teams per season
*──────────────────────────────────────────────────────────────────────────────

tab season_year

* Count distinct teams per season
preserve
    bysort season_year team_id: gen byte first_obs = (_n == 1)
    collapse (count) n_teams = team_id if first_obs, by(season_year)
    list season_year n_teams, sep(0)
    * Flag seasons with unexpected team counts
    count if n_teams != 14
    if r(N) > 0 {
        display as error "WARNING: `r(N)' season(s) with unexpected team count"
        list season_year n_teams if n_teams != 14
    }
restore

*──────────────────────────────────────────────────────────────────────────────
* 4. Player counts by team and season
*──────────────────────────────────────────────────────────────────────────────

table (season_year team_id), stat(count unique_id) nototal

*──────────────────────────────────────────────────────────────────────────────
* 5. Missing values
*──────────────────────────────────────────────────────────────────────────────

misstable summarize

*──────────────────────────────────────────────────────────────────────────────
* 6. Implausible values
*──────────────────────────────────────────────────────────────────────────────

* Players with missing minutes
count if missing(minutes)
list unique_id team_id season_year if missing(minutes), sep(0)

* Players with appearances but no recorded starts
count if !missing(appearances) & missing(starting11)
list unique_id team_id season_year if !missing(appearances) & missing(starting11), sep(0)

*──────────────────────────────────────────────────────────────────────────────
* 7. Summary statistics
*──────────────────────────────────────────────────────────────────────────────

sum minutes appearances starting11 goals, detail

*──────────────────────────────────────────────────────────────────────────────
* 8. Save
*──────────────────────────────────────────────────────────────────────────────

save "$output_dir/oberliga_panel_clean.dta", replace

display "Done. Dataset saved to $output_dir/oberliga_panel_clean.dta"
display "Observations: `c(N)' | Variables: `c(k)'"

/*******************************************************************************
* End of script
*******************************************************************************/
