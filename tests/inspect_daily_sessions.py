
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

for timeframe in ["H1", "M5"]:

    file_path = DATA / f"XAUUSDc_{timeframe}_utc.csv"
    df = pd.read_csv(file_path)

    timestamps = (
        pd.to_datetime(df["broker_timestamp"])
        .dropna()
        .sort_values()
        .reset_index(drop=True)
    )

    differences = timestamps.diff()

    gaps = differences[differences > (
        pd.Timedelta(hours=1)
        if timeframe == "H1"
        else pd.Timedelta(minutes=5)
    )]

    print("\n" + "=" * 65)
    print(f"{timeframe} DAILY SESSION INVESTIGATION")
    print("=" * 65)

    for index, duration in gaps.items():

        previous = timestamps.iloc[index - 1]
        following = timestamps.iloc[index]

        if duration <= pd.Timedelta(hours=3):

            print(
                f"{previous} -> {following} "
                f"| Gap: {duration}"
            )
