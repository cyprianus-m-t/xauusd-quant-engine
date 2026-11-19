
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUTPUT = ROOT / "reports" / "intraday_gap_audit.csv"

TIMEFRAMES = {
    "H4": pd.Timedelta(hours=4),
    "H1": pd.Timedelta(hours=1),
    "M15": pd.Timedelta(minutes=15),
    "M5": pd.Timedelta(minutes=5),
}


def export_gap_audit():

    records = []

    for timeframe, interval in TIMEFRAMES.items():

        path = DATA / f"XAUUSDc_{timeframe}_utc.csv"
        df = pd.read_csv(path)

        timestamps = (
            pd.to_datetime(df["broker_timestamp"], errors="coerce")
            .dropna()
            .sort_values()
            .reset_index(drop=True)
        )

        for i in range(1, len(timestamps)):

            previous = timestamps.iloc[i - 1]
            following = timestamps.iloc[i]
            duration = following - previous

            if duration <= interval:
                continue

            if duration > pd.Timedelta(hours=24):
                continue

            previous_time = previous.strftime("%H:%M")
            following_time = following.strftime("%H:%M")

            if (
                previous_time in ["23:00", "22:00", "23:45",
                                  "22:45", "23:55", "22:55"]
                and following_time in ["01:00", "00:00"]
            ):
                classification = "regular_rollover_candidate"
            else:
                classification = "special_session_candidate"

            records.append({
                "timeframe": timeframe,
                "previous_candle": previous,
                "following_candle": following,
                "gap_duration": str(duration),
                "previous_weekday": previous.day_name(),
                "classification": classification,
            })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    result = pd.DataFrame(records)

    result.to_csv(OUTPUT, index=False)

    print("=" * 65)
    print("INTRADAY GAP AUDIT")
    print("=" * 65)
    print(f"Total recorded gaps: {len(result)}")

    if not result.empty:
        print("\nClassification:")
        print(result["classification"].value_counts().to_string())

        print("\nTimeframe breakdown:")
        print(
            result.groupby(
                ["timeframe", "classification"]
            ).size().to_string()
        )

    print(f"\nSaved to: {OUTPUT}")


if __name__ == "__main__":
    export_gap_audit()
