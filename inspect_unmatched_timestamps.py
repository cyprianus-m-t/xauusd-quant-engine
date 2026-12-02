import pandas as pd

old = pd.read_csv("data/raw/XAUUSDc_M5_broker_time.csv")
new = pd.read_csv("data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv")

# Reconstruct original timestamps as UTC.
old["reconstructed_utc"] = pd.to_datetime(
    old["broker_timestamp"], utc=True
)

# Parse V2 UTC timestamps.
new["timestamp"] = pd.to_datetime(
    new["timestamp"], utc=True
)

# Identify timestamps present in only one dataset.
old_times = set(old["reconstructed_utc"])
new_times = set(new["timestamp"])

old_only = sorted(old_times - new_times)
new_only = sorted(new_times - old_times)

old_unmatched = old[
    old["reconstructed_utc"].isin(old_only)
].copy()

new_unmatched = new[
    new["timestamp"].isin(new_only)
].copy()

print("UNMATCHED TIMESTAMP INVESTIGATION")
print("=" * 65)

print("Original-only timestamps:", len(old_only))
print("V2-only timestamps:", len(new_only))

print("\nFIRST 30 ORIGINAL-ONLY ROWS")
print("-" * 65)

print(
    old_unmatched[
        [
            "reconstructed_utc",
            "timestamp",
            "broker_timestamp",
            "open",
            "high",
            "low",
            "close",
        ]
    ].head(30).to_string(index=False)
)

print("\nFIRST 30 V2-ONLY ROWS")
print("-" * 65)

print(
    new_unmatched[
        [
            "timestamp",
            "broker_timestamp",
            "open",
            "high",
            "low",
            "close",
        ]
    ].head(30).to_string(index=False)
)

print("\nORIGINAL-ONLY ROWS BY DATE")
print("-" * 65)

print(
    old_unmatched.groupby(
        old_unmatched["reconstructed_utc"].dt.date
    ).size().to_string()
)

print("\nV2-ONLY ROWS BY DATE")
print("-" * 65)

print(
    new_unmatched.groupby(
        new_unmatched["timestamp"].dt.date
    ).size().to_string()
)