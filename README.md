# Garmin Biometrics & Training Load Analytics Pipeline

End-to-end Python ETL, feature engineering, statistical analysis, and interactive Tableau Public dashboard tracking **112 days** of daily physiological biometrics and **151 logged workouts** (Sep 8 – Dec 28, 2026).

## Key Findings (Sep–Dec 2026)

| Metric | Daily Average |
| :--- | :---: |
| Sleep Score | **84.41** |
| HRV Status | **57.20** |
| Resting Heart Rate | **48.56 bpm** |
| Daily Avg Stress | **25.26** |
| Active Calories Burned | **643.18 kcal** |

### Core Correlations
- **Daily Stress vs. Sleep Score:** r = -0.3571 (n = 103 days) — moderate inverse relationship showing higher daytime stress correlates with lower overnight recovery quality.
- **Active Calories vs. Next-Day Resting HR:** r = +0.2701 (n = 111 days) — clear lagged cardiac load response following higher-output training days.
- **Sleep Score vs. HRV Status:** r = +0.1064 (n = 101 days)
- **Active Calories vs. Next-Day HRV:** r = +0.1035 (n = 101 days)
- **ACWR (7d:28d) vs. HRV:** r = -0.0942 (n = 100 days) — stable autonomic response across training blocks.

## Project Structure

garmin-biometrics-recovery-pipeline/
- data/archive_2026/ — Raw 4-week Garmin exports (Sleep, Stress, RHR, Activities)
- data/processed/ — Cleaned datasets & engineered feature table
- src/etl.py — Parses 4-week exports & normalizes Pool Swim yards → miles
- src/features.py — 7d/28d rolling HRV baseline, sleep debt & ACWR
- src/analysis.py — Same-day & lagged Pearson correlations + JSON summary
- tests/test_etl.py — Automated pytest data quality checks
- outputs/metrics_summary.json — Verified statistical output
- Garmin Biometrics Training Load & Physiological Recovery.twb
- pytest.ini, requirements.txt, README.md

## How to Run

pip install -r requirements.txt
python3 src/etl.py
python3 src/features.py
python3 src/analysis.py
pytest -v

## Data Engineering Highlights
- **Unit Normalization:** Converts Garmin `Pool Swim` exports from yards to miles (`distance / 1760`) directly in Python so multi-sport visuals remain proportionally scaled.
- **No Lossy Aggregation:** Keeps daily biometric telemetry (`112` rows) separate from individual workout logs (`151` rows across Strength Training, Tennis, Soccer/Football, Treadmill Running, Running, Pool Swim, Indoor Cycling, and Cycling).
- **Lagged Recovery Modeling:** Computes next-day recovery targets (`HRV`, `RHR`, `Sleep Score`) and rolling Acute:Chronic Workload Ratios (`ACWR`) to evaluate training fatigue objectively.