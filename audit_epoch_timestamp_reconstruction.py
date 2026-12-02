
import pandas as pd
from pathlib import Path

ORIGINAL_FILE = Path(
    "data/raw/XAUUSDc_M5_broker_time.csv"
)

V2_FILE = Path(
    "data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv"
)

# Load source datasets without modifying them.
original = pd.read_csv(ORIGINAL_FILE)
v2 = pd.read_csv(V2_FILE)

# Reconstruct original UTC timestamps.
original["timestamp"] = pd.to_datetime(
    original["broker_timestamp"],
    utc=True
)

# Reconstruct UTC timestamps directly from MT5 Unix epoch.
v2["timestamp"] = pd.to_datetime(
    v2["mt5_time"],
    unit="s",
    utc=True
)

# Identify timestamp overlap and differences.
original_times = set(original["timestamp"])
v2_times = set(v2["timestamp"])

matched_times = original_times & v2_times
original_only = sorted(original_times - v2_times)
v2_only = sorted(v2_times - original_times)

print("=" * 100)
print("FULL DATASET TIMESTAMP RECONSTRUCTION")
print("=" * 100)

print("\nCOUNTS")
print("-" * 100)
print("Original rows:", len(original))
print("V2 rows:", len(v2))
print("Matched timestamps:", len(matched_times))
print("Unmatched original timestamps:", len(original_only))
print("Unmatched V2 timestamps:", len(v2_only))

print("\nOHLC EXACT MATCH VALIDATION")
print("-" * 100)

original_matched = (
    original[original["timestamp"].isin(matched_times)]
    .set_index("timestamp")
    .sort_index()
)

v2_matched = (
    v2[v2["timestamp"].isin(matched_times)]
    .set_index("timestamp")
    .sort_index()
)

for column in ["open", "high", "low", "close"]:
    matches = (
        original_matched[column]
        .eq(v2_matched[column])
    )

    print(
        f"{column}: exact matches = "
        f"{matches.sum():,} / {len(matches):,}"
    )

print("\nTIMESTAMP RANGE VALIDATION")
print("-" * 100)
print(
    "Original reconstructed UTC:",
    original["timestamp"].min(),
    "to",
    original["timestamp"].max()
)
print(
    "V2 UTC timestamps:",
    v2["timestamp"].min(),
    "to",
    v2["timestamp"].max()
)

print("\n" + "=" * 100)
print("ORIGINAL-ONLY TIMESTAMP INVESTIGATION")
print("=" * 100)

if original_only:
    print("Count:", len(original_only))
    print("First:", original_only[0])
    print("Last:", original_only[-1])

    print("\nFIRST 20 ORIGINAL-ONLY TIMESTAMPS")
    for timestamp in original_only[:20]:
        print(timestamp)

    print("\nLAST 20 ORIGINAL-ONLY TIMESTAMPS")
    for timestamp in original_only[-20:]:
        print(timestamp)

    print("\nORIGINAL-ONLY DAILY DISTRIBUTION")
    print(
        pd.Series(original_only)
        .dt.date
        .value_counts()
        .sort_index()
        .to_string()
    )
else:
    print("No original-only timestamps.")

print("\n" + "=" * 100)
print("V2-ONLY TIMESTAMP INVESTIGATION")
print("=" * 100)

if v2_only:
    print("Count:", len(v2_only))
    print("First:", v2_only[0])
    print("Last:", v2_only[-1])

    print("\nFIRST 20 V2-ONLY TIMESTAMPS")
    for timestamp in v2_only[:20]:
        print(timestamp)

    print("\nLAST 20 V2-ONLY TIMESTAMPS")
    for timestamp in v2_only[-20:]:
        print(timestamp)

    print("\nV2-ONLY DAILY DISTRIBUTION")
    print(
        pd.Series(v2_only)
        .dt.date
        .value_counts()
        .sort_index()
        .to_string()
    )
else:
    print("No V2-only timestamps.")

print("\n" + "=" * 100)
print("UNMATCHED TIMESTAMP INVESTIGATION COMPLETE")
print("=" * 100)