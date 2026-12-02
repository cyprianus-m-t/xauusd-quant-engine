import pandas as pd
from pathlib import Path

FILE = Path(
    "data/corrected_utc/XAUUSDc_M5_utc_corrected.csv"
)

df = pd.read_csv(FILE)
timestamps = pd.to_datetime(df["timestamp"], utc=True)

deltas = timestamps.diff()

gaps = deltas[
    (deltas > pd.Timedelta(minutes=5))
    & (deltas < pd.Timedelta(hours=24))
]

gap_data = pd.DataFrame({
    "previous_timestamp": timestamps.iloc[gaps.index - 1].to_numpy(),
    "next_timestamp": timestamps.iloc[gaps.index].to_numpy(),
    "gap_minutes": gaps.dt.total_seconds().to_numpy() / 60
})

print("=" * 100)
print("M5 SHORT GAP INVESTIGATION")
print("=" * 100)

print("\nSHORT GAP COUNT:", len(gap_data))

print("\nGAP DURATION DISTRIBUTION:")
print(
    gap_data["gap_minutes"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nALL SHORT GAPS:")
print(
    gap_data.sort_values("previous_timestamp")
    .to_string(index=False)
)

print("\n" + "=" * 100)
print("SHORT GAP INVESTIGATION COMPLETE")
print("=" * 100)