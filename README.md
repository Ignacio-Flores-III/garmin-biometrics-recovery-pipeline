# Garmin Biometrics: Training Load & Physiological Recovery

An end-to-end data analytics project cleaning, standardizing, and visualizing personal biometric data from a Garmin Forerunner 265 wearable.

## Pipeline Architecture
1. **ETL (`Main.py`):** Ingests multi-sheet Garmin exports (`Activities`, `Sleep`, `Stress`), cleans missing values, handles placeholder indicators (`--`), normalizes swimming distance metrics from yards to miles, and compiles an aggregate daily dataset (`garmin_unified_master.csv`).
2. **Interactive Visualization:** Tableau Public dashboard featuring dual-axis longitudinal recovery trends (Daily Workout Volume vs. Overnight HRV), multi-sport caloric expenditure, and linear regression modeling daytime stress against sleep score architecture.

## Interactive Dashboard
- [View Live Dashboard on Tableau Public](YOUR_TABLEAU_PUBLIC_URL_HERE)

## Tech Stack
- **Language / Libraries:** Python 3, Pandas, OpenPyXL
- **BI / Visualization:** Tableau Public