
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
AUDIT_FILE = ROOT / "reports" / "intraday_gap_audit.csv"

EXPECTED_TIMEFRAMES = {"H4", "H1", "M15", "M5"}

def test_gap_audit():

    assert AUDIT_FILE.exists(), "Gap audit CSV does not exist."

    df = pd.read_csv(AUDIT_FILE)

    required_columns = {
        "timeframe",
        "previous_candle",
        "following_candle",
        "gap_duration",
        "previous_weekday",
        "classification",
    }

    assert required_columns.issubset(df.columns)

    assert not df.empty

    assert set(df["timeframe"]).issubset(EXPECTED_TIMEFRAMES)

    assert df[
        ["previous_candle", "following_candle", "gap_duration"]
    ].notna().all().all()

    previous = pd.to_datetime(df["previous_candle"])
    following = pd.to_datetime(df["following_candle"])
    duration = following - previous

    assert (duration > pd.Timedelta(0)).all()
    assert (duration <= pd.Timedelta(hours=24)).all()

    assert not df.duplicated(
        ["timeframe", "previous_candle", "following_candle"]
    ).any()

    assert set(df["classification"]).issubset({
        "regular_rollover_candidate",
        "special_session_candidate",
    })

    print("\nGAP AUDIT VALIDATION")
    print("=" * 50)
    print(f"Total records: {len(df)}")
    print("Duplicate records: 0")
    print("Invalid durations: 0")
    print("Missing required fields: 0")
    print("Audit structure: VALID")


if __name__ == "__main__":
    test_gap_audit()
