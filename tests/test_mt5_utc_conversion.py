import pandas as pd
from pathlib import Path

file_path = Path("data/raw/XAUUSDc_H1.csv")

df = pd.read_csv(file_path)

# Remove the incorrect UTC label, preserving the broker's clock reading.
server_time = pd.to_datetime(df["timestamp"]).dt.tz_localize(None)

# Interpret broker clock readings using HFM's UTC+2 / UTC+3 DST schedule.
df["timestamp_utc"] = (
    server_time
    .dt.tz_localize(
        "Europe/Helsinki",
        ambiguous="NaT",
        nonexistent="NaT"
    )
    .dt.tz_convert("UTC")
)

print("\n========== MT5 UTC CONVERSION TEST ==========")

print("\nOriginal latest timestamp:")
print(df["timestamp"].iloc[-1])

print("\nConverted latest timestamp:")
print(df["timestamp_utc"].iloc[-1])

print("\n========== TRANSITION SAMPLES ==========")

for date in ["2025-03-31", "2025-10-27", "2026-03-30", "2026-10-26"]:
    target = pd.Timestamp(date)

    section = df[
        (server_time >= target - pd.Timedelta(hours=2)) &
        (server_time <= target + pd.Timedelta(hours=5))
    ]

    print(f"\n--- {date} ---")
    print(
        section[["timestamp", "timestamp_utc"]]
        .to_string(index=False)
    )

print("\n========== VALIDATION ==========")
print("Missing converted timestamps:", df["timestamp_utc"].isna().sum())
print("Duplicate converted timestamps:", df["timestamp_utc"].duplicated().sum())
print("Chronological order:", df["timestamp_utc"].is_monotonic_increasing)