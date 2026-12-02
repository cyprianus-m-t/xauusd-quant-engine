import pandas as pd
from pathlib import Path

FILE = Path(
    "data/corrected_utc/XAUUSDc_M5_utc_corrected.csv"
)

df = pd.read_csv(FILE)

timestamps = pd.to_datetime(df["timestamp"], utc=True)
deltas = timestamps.diff().dropna()

print("=" * 100)
print("CORRECTED M5 MARKET-DATA CONTINUITY AUDIT")
print("=" * 100)

print("\nTOTAL CANDLES:", len(df))
print("FIRST CANDLE:", timestamps.iloc[0])
print("LAST CANDLE:", timestamps.iloc[-1])

print("\nTIME DIFFERENCE DISTRIBUTION:")
print(deltas.value_counts().head(15).to_string())

normal_interval = pd.Timedelta(minutes=5)
gaps = deltas[deltas > normal_interval]

print("\nCONTINUITY SUMMARY")
print("-" * 100)
print("Normal 5-minute intervals:", (deltas == normal_interval).sum())
print("Intervals longer than 5 minutes:", len(gaps))
print("Intervals shorter than 5 minutes:", (deltas < normal_interval).sum())

if not gaps.empty:

    gap_positions = gaps.index

    gap_data = pd.DataFrame({
        "previous_timestamp": timestamps.iloc[gap_positions - 1].to_numpy(),
        "next_timestamp": timestamps.iloc[gap_positions].to_numpy(),
        "interval_minutes": (
            gaps.dt.total_seconds().to_numpy() / 60
        )
    })

    gap_data = gap_data.sort_values(
        "interval_minutes", ascending=False
    )

    print("\nLARGEST 20 GAPS")
    print("-" * 100)
    print(gap_data.head(20).to_string(index=False))

print("\n" + "=" * 100)
print("M5 CONTINUITY AUDIT COMPLETE")
print("=" * 100)