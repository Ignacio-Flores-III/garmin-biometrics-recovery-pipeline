from src.etl import load_daily_biometrics, load_activities
from src.features import build_features


def test_daily_biometrics_no_duplicate_dates():
    df = load_daily_biometrics()
    assert len(df) >= 100
    assert df["date"].is_unique


def test_pool_swim_converted_to_miles():
    act = load_activities()
    swims = act[act["Activity Type"] == "Pool Swim"]
    assert not swims.empty
    assert swims["distance_mi"].max() < 5.0


def test_features_columns_and_bounds():
    daily = load_daily_biometrics()
    act = load_activities()
    feat = build_features(daily, act)
    for col in ["hrv_7d_avg", "sleep_debt_min", "acwr", "daily_calories"]:
        assert col in feat.columns
    assert (feat["daily_calories"] >= 0).all()
