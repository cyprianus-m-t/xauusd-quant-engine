import pandas as pd
from pathlib import Path

FILE = Path(
    "data/corrected_utc/XAUUSDc_M5_utc_corrected.csv"
)

df = pd.read_csv(FILE)

df["timestamp"] = pd.to_datetime(
    df["timestamp"], utc=True
)

deltas = df["timestamp"].diff()

exceptional = deltas[
    (deltas > pd.Timedelta(minutes=5))
    & (deltas < pd.Timedelta(hours=24))
    & (deltas != pd.Timedelta(minutes=65))
]

print("=" * 100)
print("M5 EXCEPTIONAL GAP INVESTIGATION")
print("=" * 100)

for position in exceptional.index:

    previous_time = df.loc[position - 1, "timestamp"]
    next_time = df.loc[position, "timestamp"]

    duration = deltas.loc[position].total_seconds() / 60

    print("\n" + "=" * 100)
    print("GAP DURATION:", duration, "minutes")
    print("PREVIOUS CANDLE:", previous_time)
    print("NEXT CANDLE:", next_time)
    print("-" * 100)

    start = max(0, position - 3)
    end = min(len(df), position + 4)

    print(
        df.iloc[start:end].to_string(index=False)
    )

print("\n" + "=" * 100)
print("EXCEPTIONAL GAP INVESTIGATION COMPLETE")
print("=" * 100)