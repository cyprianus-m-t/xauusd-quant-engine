import pandas as pd

old = pd.read_csv("data/raw/XAUUSDc_M5_broker_time.csv")
new = pd.read_csv("data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv")

# Interpret the original broker_timestamp as UTC.
old["broker_timestamp"] = pd.to_datetime(
    old["broker_timestamp"], utc=True
)

new["timestamp"] = pd.to_datetime(
    new["timestamp"], utc=True
)

old = old.set_index("broker_timestamp").sort_index()
new = new.set_index("timestamp").sort_index()

print("ORIGINAL BROKER TIMESTAMP vs V2 EPOCH TIMESTAMP")
print()

print("Original rows:", len(old))
print("V2 rows:", len(new))

matched = old.join(
    new,
    how="inner",
    lsuffix="_old",
    rsuffix="_v2",
)

print("Matched timestamps:", len(matched))
print()

for column in ["open", "high", "low", "close"]:
    difference = (
        matched[f"{column}_old"] -
        matched[f"{column}_v2"]
    ).abs()

    print(
        f"{column.upper()}: "
        f"exact matches = {(difference < 0.000001).sum()} / {len(matched)}, "
        f"median difference = {difference.median():.5f}, "
        f"maximum difference = {difference.max():.5f}"
    )

print("\nFIRST THREE MATCHED ROWS:")
print(
    matched[
        [
            "close_old",
            "close_v2",
            "volume_old",
            "volume_v2",
        ]
    ].head(3)
)