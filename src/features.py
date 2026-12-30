import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"


def parse_duration_minutes(val) -> float:
    if pd.isna(val) or str(val).strip() in {"", "--"}:
        return np.nan
    s = str(val)
    h = re.search(r"(\d+)\s*h", s)
    m = re.search(r"(\d+)\s*min", s)
    hours = int(h.group(1)) if h else 0
    mins = int(m.group(1)) if m else 0
    return float(hours * 60 + mins)


def build_features(daily: pd.DataFrame, activities: pd.DataFrame) -> pd.DataFrame:
    df = daily.copy().sort_values("date").reset_index(drop=True)

    # Sleep duration & sleep debt
    df["sleep_duration_min"] = df["sleep_duration"].apply(parse_duration_minutes)
    df["sleep_need_min"] = df["sleep_need"].apply(parse_duration_minutes)
    df["sleep_debt_min"] = df["sleep_need_min"] - df["sleep_duration_min"]

    # 7-day rolling HRV baseline & % deviation
    df["hrv_7d_avg"] = df["hrv_status"].rolling(window=7, min_periods=3).mean()
    df["hrv_7d_std"] = df["hrv_status"].rolling(window=7, min_periods=3).std()
    df["hrv_pct_vs_7d"] = ((df["hrv_status"] - df["hrv_7d_avg"]) / df["hrv_7d_avg"]) * 100

    # Daily training load (calories & distance) merged cleanly without mixing activity types
    daily_load = (
        activities.groupby("date", as_index=False)
        .agg(
            daily_calories=("Calories", "sum"),
            daily_distance_mi=("distance_mi", "sum"),
            workout_count=("Activity Type", "count"),
        )
    )
    df = df.merge(daily_load, on="date", how="left")
    df[["daily_calories", "daily_distance_mi", "workout_count"]] = df[
        ["daily_calories", "daily_distance_mi", "workout_count"]
    ].fillna(0)

    # Acute (7d) : Chronic (28d) Workload Ratio (ACWR)
    df["acute_load_7d"] = df["daily_calories"].rolling(window=7, min_periods=1).mean()
    df["chronic_load_28d"] = df["daily_calories"].rolling(window=28, min_periods=7).mean()
    df["acwr"] = np.where(
        df["chronic_load_28d"] > 0,
        df["acute_load_7d"] / df["chronic_load_28d"],
        np.nan,
    )
    return df


if __name__ == "__main__":
    daily = pd.read_csv(PROCESSED_DIR / "garmin_2026_daily_clean.csv", parse_dates=["date"])
    activities = pd.read_csv(PROCESSED_DIR / "activities_2026_clean.csv", parse_dates=["date"])
    enriched = build_features(daily, activities)
    out = PROCESSED_DIR / "garmin_2026_features.csv"
    enriched.to_csv(out, index=False)
    print(f"Saved enriched feature dataset: {out} ({len(enriched)} rows, {len(enriched.columns)} cols)")
