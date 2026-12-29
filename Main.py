python3 - <<'EOF'
import pandas as pd
import glob

# 1. Combine all 4-week daily Sleep files (has Score, HRV Status, Quality, Body Battery, RHR)
sleep_files = ["Sleep-2 copy.csv", "Sleep-3.csv", "Sleep-4.csv", "Sleep-5.csv"]
sleep_dfs = []
for f in sleep_files:
    df = pd.read_csv(f)
    df.rename(columns={
        df.columns[0]: "date",
        "Score": "sleep_score",
        "HRV Status": "hrv_status",
        "Quality": "sleep_quality",
        "Body Battery": "body_battery",
        "Resting Heart Rate": "rhr_sleep"
    }, inplace=True)
    sleep_dfs.append(df[["date", "sleep_score", "hrv_status", "sleep_quality", "body_battery", "Duration", "rhr_sleep"]])

sleep_all = pd.concat(sleep_dfs, ignore_index=True)
sleep_all["date"] = pd.to_datetime(sleep_all["date"], errors="coerce")
for col in ["sleep_score", "hrv_status", "body_battery", "rhr_sleep"]:
    sleep_all[col] = pd.to_numeric(sleep_all[col], errors="coerce")
sleep_all = sleep_all.dropna(subset=["date"]).drop_duplicates(subset=["date"]).sort_values("date")

# 2. Combine all 4-week daily Stress files
stress_files = [
    "Stress-2026-12-28 copy.csv",
    "Stress-2026-12-28-2.csv",
    "Stress-2026-12-28-3.csv",
    "Stress-2026-12-28-4.csv"
]
stress_all = pd.concat([
    pd.read_csv(f).rename(columns={pd.read_csv(f).columns[0]: "date", "Stress": "daily_avg_stress"})
    for f in stress_files
], ignore_index=True)
stress_all["date"] = pd.to_datetime(stress_all["date"], errors="coerce")
stress_all["daily_avg_stress"] = pd.to_numeric(stress_all["daily_avg_stress"], errors="coerce")
stress_all = stress_all.dropna(subset=["date"]).drop_duplicates(subset=["date"])

# 3. Combine all 4-week daily Resting Heart Rate files
rhr_files = [
    "Resting Heart Rate-2026-12-28.csv",
    "Resting Heart Rate-2026-12-28-2.csv",
    "Resting Heart Rate-2026-12-28-3.csv",
    "Resting Heart Rate-2026-12-28-4.csv"
]
rhr_all = pd.concat([
    pd.read_csv(f).rename(columns={pd.read_csv(f).columns[0]: "date", "Resting Heart Rate": "resting_hr"})
    for f in rhr_files
], ignore_index=True)
rhr_all["date"] = pd.to_datetime(rhr_all["date"], errors="coerce")
rhr_all["resting_hr"] = pd.to_numeric(rhr_all["resting_hr"], errors="coerce")
rhr_all = rhr_all.dropna(subset=["date"]).drop_duplicates(subset=["date"])

# 4. Merge into one clean daily biometric master
master = sleep_all.merge(stress_all, on="date", how="outer").merge(rhr_all, on="date", how="outer")
master["resting_hr"] = master["resting_hr"].fillna(master["rhr_sleep"])
master.drop(columns=["rhr_sleep"], inplace=True)
master = master.sort_values("date").reset_index(drop=True)
master.to_csv("garmin_2026_daily_master.csv", index=False)

print("=== DAILY BIOMETRICS SAVED: garmin_2026_daily_master.csv ===")
print("Total days:", len(master))
print("Date range:", master["date"].min().date(), "to", master["date"].max().date())
print("Days with BOTH Stress & Sleep Score:", master[["daily_avg_stress", "sleep_score"]].dropna().shape[0])
print("Days with HRV Status:", master["hrv_status"].dropna().shape[0])

# 5. Also verify your full unmixed Activities copy.csv
act = pd.read_csv("Activities copy.csv")
act["Distance"] = pd.to_numeric(act["Distance"], errors="coerce").fillna(0)
act["Calories"] = pd.to_numeric(act["Calories"].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
print("\n=== ACTIVITIES COPY.CSV SUMMARY (UNMIXED) ===")
print(act.groupby("Activity Type")[["Calories", "Distance"]].sum().sort_values("Calories", ascending=False))
EOF
