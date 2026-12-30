from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT / "data" / "archive_2026"
PROCESSED_DIR = ROOT / "data" / "processed"


def load_daily_biometrics(raw_dir: Path = ARCHIVE_DIR) -> pd.DataFrame:
    """Load and merge 4-week daily Sleep, Stress, and Resting Heart Rate CSVs."""
    sleep_files = [
        raw_dir / "Sleep-2 copy.csv",
        raw_dir / "Sleep-3.csv",
        raw_dir / "Sleep-4.csv",
        raw_dir / "Sleep-5.csv",
    ]
    sleep_dfs = []
    for f in sleep_files:
        df = pd.read_csv(f)
        df = df.rename(
            columns={
                df.columns[0]: "date",
                "Score": "sleep_score",
                "HRV Status": "hrv_status",
                "Quality": "sleep_quality",
                "Body Battery": "body_battery",
                "Resting Heart Rate": "rhr_sleep",
                "Duration": "sleep_duration",
                "Sleep Need": "sleep_need",
            }
        )
        sleep_dfs.append(
            df[
                [
                    "date",
                    "sleep_score",
                    "hrv_status",
                    "sleep_quality",
                    "body_battery",
                    "sleep_duration",
                    "sleep_need",
                    "rhr_sleep",
                ]
            ]
        )

    sleep_all = pd.concat(sleep_dfs, ignore_index=True)
    sleep_all["date"] = pd.to_datetime(sleep_all["date"], errors="coerce")
    for col in ["sleep_score", "hrv_status", "body_battery", "rhr_sleep"]:
        sleep_all[col] = pd.to_numeric(sleep_all[col], errors="coerce")
    sleep_all = (
        sleep_all.dropna(subset=["date"])
        .drop_duplicates(subset=["date"])
        .sort_values("date")
    )

    stress_files = [
        raw_dir / "Stress-2026-12-28 copy.csv",
        raw_dir / "Stress-2026-12-28-2.csv",
        raw_dir / "Stress-2026-12-28-3.csv",
        raw_dir / "Stress-2026-12-28-4.csv",
    ]
    stress_dfs = []
    for f in stress_files:
        df = pd.read_csv(f)
        df = df.rename(columns={df.columns[0]: "date", "Stress": "daily_avg_stress"})
        stress_dfs.append(df[["date", "daily_avg_stress"]])

    stress_all = pd.concat(stress_dfs, ignore_index=True)
    stress_all["date"] = pd.to_datetime(stress_all["date"], errors="coerce")
    stress_all["daily_avg_stress"] = pd.to_numeric(
        stress_all["daily_avg_stress"], errors="coerce"
    )
    stress_all = stress_all.dropna(subset=["date"]).drop_duplicates(subset=["date"])

    rhr_files = [
        raw_dir / "Resting Heart Rate-2026-12-28.csv",
        raw_dir / "Resting Heart Rate-2026-12-28-2.csv",
        raw_dir / "Resting Heart Rate-2026-12-28-3.csv",
        raw_dir / "Resting Heart Rate-2026-12-28-4.csv",
    ]
    rhr_dfs = []
    for f in rhr_files:
        df = pd.read_csv(f)
        df = df.rename(columns={df.columns[0]: "date", "Resting Heart Rate": "resting_hr"})
        rhr_dfs.append(df[["date", "resting_hr"]])

    rhr_all = pd.concat(rhr_dfs, ignore_index=True)
    rhr_all["date"] = pd.to_datetime(rhr_all["date"], errors="coerce")
    rhr_all["resting_hr"] = pd.to_numeric(rhr_all["resting_hr"], errors="coerce")
    rhr_all = rhr_all.dropna(subset=["date"]).drop_duplicates(subset=["date"])

    master = (
        sleep_all.merge(stress_all, on="date", how="outer")
        .merge(rhr_all, on="date", how="outer")
    )
    master["resting_hr"] = master["resting_hr"].fillna(master["rhr_sleep"])
    master = master.drop(columns=["rhr_sleep"]).sort_values("date").reset_index(drop=True)
    return master


def load_activities(path: Path = ROOT / "Activities_2026.csv") -> pd.DataFrame:
    """Load unmixed Activities_2026.csv and normalize Pool Swim yards to miles."""
    act = pd.read_csv(path)
    act["Date"] = pd.to_datetime(act["Date"], errors="coerce")
    act["date"] = act["Date"].dt.normalize()
    act["Distance"] = pd.to_numeric(act["Distance"], errors="coerce").fillna(0.0)
    act["Calories"] = pd.to_numeric(
        act["Calories"].astype(str).str.replace(",", "", regex=False),
        errors="coerce",
    ).fillna(0.0)
    act["distance_mi"] = act.apply(
        lambda r: round(r["Distance"] / 1760.0, 4)
        if r["Activity Type"] == "Pool Swim"
        else r["Distance"],
        axis=1,
    )
    return act


if __name__ == "__main__":
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    daily = load_daily_biometrics()
    activities = load_activities()
    daily.to_csv(PROCESSED_DIR / "garmin_2026_daily_clean.csv", index=False)
    activities.to_csv(PROCESSED_DIR / "activities_2026_clean.csv", index=False)
    print(f"Saved {len(daily)} daily biometric rows and {len(activities)} activities.")
