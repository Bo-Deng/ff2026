# roblox & friends — Fantasy league newsletter

Static public archive of weekly statistical reports. Includes 2026 weekly results, annotated matchup graphs, and a shared methodology page.

## Publish with GitHub Pages

1. Use the public repository `Bo-Deng/ff2026`, with `main` as its default branch.
2. Commit the contents of this package at the repository root, including `.github/workflows/pages.yml`.
3. In **Settings → Pages → Build and deployment**, choose **GitHub Actions**.
4. Push to `main` or run **Publish newsletter** from the Actions tab.
5. The completed deployment provides the live Pages URL.

No paid services, API keys, JavaScript framework, or external build dependencies are required. A Python-only build produces `docs/`.

## Edit and add reports

- Edit prose in `content/week-XX.html`.
- Add the matching summary JSON to `data/week-XX.json`.
- Add the annotated chart to `docs/assets/week-XX.png`.
- Run `python3 scripts/build_site.py`.
- The homepage reads its standings, matchup projections and season odds from `data/dashboard.json`. Refresh the forecast snapshot separately from report prose.

All links are relative so the site works under a GitHub project-site path. The homepage is `docs/index.html`. Large raw analysis bundles are deliberately excluded from the public repository.

## Local preview

Run `python3 -m http.server --directory docs 8000` and open http://localhost:8000. No external requests are needed to render the site.

## Data and model notes

Scores are reconciled effective-lineup results and remain subject to NFL stat corrections. Probability charts are experimental, not archived live Sleeper probabilities. Details and caveats are in `docs/methodology.html`.

Attribution: Sleeper league data and projections; nflverse/nflfastR play-by-play (CC BY 4.0); DynastyProcess/ffverse player-ID crosswalk. Keep attribution on republished charts and reports. This repository contains public report summaries and charts, not full NFL datasets or private credentials.

## League dashboard

The homepage shows standings through the latest completed week, optimized lineups and win odds for the forecast week, and playoff/bye/championship probabilities from 100,000 simulated seasons. Assumptions and snapshot time are visible on the page.

- The raw forecast input stays outside this public repository. It contains rosters, weekly projections, schedule, uncertainty parameters and weekly replacement levels under `replacements`.
- `scripts/simulate_season.py --input /path/to/private-forecast-input.json` optimizes each team's lineup and regenerates the display-only `data/dashboard.json`. Running it locally requires NumPy and SciPy. It does not fetch data.
- `scripts/dashboard_view.py` renders the dashboard; the Pages build only needs the Python standard library.

The forecast week excludes current Out/IR players and reserve slots. Future weeks permit projected recovery and reserve activation. No actual waiver transactions, competitive claims, new injuries or trades are modeled. Unavoidable empty slots use generic replacement forecasts: the median of the top five unrostered projected players at the position for each week. FLEX uses the best RB/WR/TE baseline. These fill only vacancies and include position-level uncertainty. The six-team fixed bracket starts Week 15, with two byes and the championship in Week 17.

Updating the site does not automatically refresh source projections. Refresh frozen inputs before rerunning the season model. Scores are experimental model draws, not Sleeper's official odds.

## Game of the Week

`data/gotw.json` holds the commissioner’s official Weeks 2–13 schedule and completed scores. The dashboard highlights the latest result, identifies the losing team as the weekly punishment recipient, lists future fixtures and marks the upcoming GOTW matchup card. Earlier results are available in the collapsed history. Update completed scores when advancing the weekly snapshot, then rebuild. `Alexis` is the display alias for `alexisssssssssssssss`.

## Repeatable source refresh

Start from a fresh `main` checkout. `python3 scripts/refresh_forecast.py --private-dir /tmp/ff2026-private` fetches current league settings/state, users, player availability, rosters, completed weekly stats, all matchup schedules, bracket and remaining weekly projections. Keep the private directory outside the repository. Use `--use-cache` only for source files fetched during the current run. The private input and raw payloads are never published.

Run `python3 scripts/simulate_season.py --input /tmp/ff2026-private/forecast-input.json`, review the private `gotw-verified.json` against `data/gotw.json`, then build. The refresh stops on missing inputs or existing report score discrepancies; reconcile affected report prose and charts before publication. Newly completed weeks still require a complete effective-lineup and play-by-play report workflow before adding reports. During the playoffs, the winners bracket provides official pairings and completed-round winners. The dashboard lists matchups in contention for the league title.

The retained positional uncertainty constants are in `data/model-uncertainty.json`; a full-rank reconstruction from previous public forecasts reproduced all matchup variances within 1e-8 points squared. Defense supplements use five NFL-average pseudo-games. A rolling Weeks 2–8 check (210 team-games) gave missing-counter aggregate RMSE 1.500 versus 1.621 without shrinkage. This validates the supplement only and is not a calibration claim for overall win odds.

## In-progress week snapshots

The source refresh also checks ESPN game status for each NFL date in the current Sleeper projection schedule. Completed NFL games lock the current Sleeper starting slots at their earned points, including zero or negative scores, with zero remaining variance. Bench players and free agents from those games cannot be newly selected. Unplayed slots use the unchanged optimizer, replacement rules and positional uncertainty constants. Future weeks release those locks and re-optimize normally. An active NFL game or a mismatch between locked points and the current official team score stops the refresh; do not publish a partially reconciled snapshot.

Run `python3 -m unittest discover -s tests` with NumPy/SciPy available to check earned-point locks, missing projections, return eligibility, exclusions and replacement vacancies. Fantasy standings, reports and GOTW punishment advance only after the fantasy week is complete.

Late-week replacement pools still require five eligible free agents at a position. A smaller pool is displayed as unavailable, never as a zero or a smaller-sample median. Fully rostered or earned slots can still be forecast; a vacancy without a verified eligible replacement level stops publication. FLEX can use any verified RB/WR/TE level.

## Rebuilding final reports

`scripts/report_week.py --private-dir /tmp/current-run --week 11` builds the report from fresh private Sleeper matchup/stat/projection snapshots, preceding weekly results, the DynastyProcess `db_playerids.csv` crosswalk (saved as `playerids.csv`), and nflverse `play_by_play_2026.parquet` (saved as `pbp-2026.parquet`). Install pandas, pyarrow, matplotlib, NumPy and SciPy locally. Raw files stay private. The workflow requires final NFL games, unique effective starters, and official point reconciliation. Offensive and kicking scoring is mapped to plays; defense and unlocalized scoring settle at game end and are excluded from pivotal-play labels. This limitation is visible in each generated report and chart. Existing Week 9 remains unchanged.

## Checking Sleeper AutoSubs

The public matchup API provides official starters and scores. To check assigned AutoSubs, run the refresh with `SLEEPER_AUTH_TOKEN` set in the environment to a valid Sleeper session token for a league member. The refresh queries the web app’s `matchup_legs.subs` field and stops if the signed-in lookup fails. That field records assignments. Official scores still come from the public matchup API. Keep the token out of commands, files and logs.

When signed-in access is unavailable, pass `--autosubs-file` with a private JSON file such as `{"week":14,"assignments":{"7":{"12495":"5846"}}}`. The mapping is roster ID → starter ID → substitute ID. The refresh uses only assignments for the forecast week and labels eligible unplayed substitutes as projected AutoSubs on the dashboard.
