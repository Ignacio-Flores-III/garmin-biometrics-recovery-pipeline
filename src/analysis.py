import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUTS_DIR = ROOT / "outputs"


def run_analysis(df: pd.DataFrame) -> dict:
    df = df.sort_values("date").reset_index(drop=True)
    # Create next-day recovery targets to check lagged training load impact
    df["next_day_hrv"] = df["hrv_status"].shift(-1)
    df["next_day_rhr"] = df["resting_hr"].shift(-1)
    df["next_day_sleep"] = df["sleep_score"].shift(-1)

    pairs = {
        "stress_vs_sleep_score": ("daily_avg_stress", "sleep_score"),
        "stress_vs_hrv": ("daily_avg_stress", "hrv_status"),
        "sleep_score_vs_hrv": ("sleep_score", "hrv_status"),
        "calories_vs_next_day_hrv": ("daily_calories", "next_day_hrv"),
        "calories_vs_next_day_rhr": ("daily_calories", "next_day_rhr"),
        "calories_vs_next_day_sleep": ("daily_calories", "next_day_sleep"),
        "acwr_vs_hrv": ("acwr", "hrv_status"),
    }

    correlations = {}
    for name, (x, y) in pairs.items():
        sub = df[[x, y]].dropna()
        correlations[name] = {
            "pearson_r": round(float(sub[x].corr(sub[y])), 4) if len(sub) >= 3 else None,
            "n_days": int(len(sub)),
        }

    summary = {
        "date_range": {
            "start": str(df["date"].min().date()),
            "end": str(df["date"].max().date()),
            "total_days": int(len(df)),
        },
        "averages": {
            "sleep_score": round(float(df["sleep_score"].mean()), 2),
            "hrv_status": round(float(df["hrv_status"].mean()), 2),
            "resting_hr": round(float(df["resting_hr"].mean()), 2),
            "daily_avg_stress": round(float(df["daily_avg_stress"].mean()), 2),
            "daily_calories": round(float(df["daily_calories"].mean()), 2),
        },
        "correlations": correlations,
    }
    return summary


if __name__ == "__main__":
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    feat = pd.read_csv(PROCESSED_DIR / "garmin_2026_features.csv", parse_dates=["date"])
    summary = run_analysis(feat)
    out = OUTPUTS_DIR / "metrics_summary.json"
    out.write_text(json.dumps(summary, indent=2))
    print(f"Saved statistical summary to {out}")
    print(json.dumps(summary, indent=2))
