import pandas as pd

old = pd.read_csv("data/raw/XAUUSDc_M5_broker_time.csv")
new = pd.read_csv("data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv")

old["timestamp"] = pd.to_datetime(old["timestamp"], utc=True)
new["timestamp"] = pd.to_datetime(new["timestamp"], utc=True)

old = old.set_index("timestamp").sort_index()
new = new.set_index("timestamp").sort_index()

for day, offset in [
    ("2025-09-23", 36),
    ("2026-01-26", 24),
    ("2026-08-05", 36),
]:
    print("\n" + "=" * 80)
    print(f"DATE: {day}")
    print("=" * 80)

    start = pd.Timestamp(day, tz="UTC")
    end = start + pd.Timedelta(days=1)

    original = old.loc[
        (old.index >= start) & (old.index < end)
    ]

    for timestamp, old_row in original.iterrows():
        v2_timestamp = timestamp + pd.Timedelta(minutes=offset * 5)

        if v2_timestamp in new.index:
            new_row = new.loc[v2_timestamp]

            print("\nOriginal timestamp:", timestamp)
            print("Original broker timestamp:", old_row["broker_timestamp"])
            print("Original close:", old_row["close"])

            print("V2 MT5 epoch:", new_row["mt5_time"])
            print("V2 timestamp:", new_row.name)
            print("V2 broker timestamp:", new_row["broker_timestamp"])
            print("V2 close:", new_row["close"])

            break