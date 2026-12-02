from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")

TIMEFRAMES = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]

OHLC = ["open", "high", "low", "close"]

print("=" * 100)
print("ALL-TIMEFRAME UTC TIMESTAMP RECONSTRUCTION VALIDATION")
print("=" * 100)

for timeframe in TIMEFRAMES:

    print(f"\nTIMEFRAME: {timeframe}")
    print("-" * 100)

    standard_file = RAW_DIR / f"XAUUSDc_{timeframe}.csv"
    broker_file = RAW_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"

    standard = pd.read_csv(standard_file)
    broker = pd.read_csv(broker_file)

    standard["timestamp"] = pd.to_datetime(
        standard["timestamp"], utc=True
    )

    broker["reconstructed_utc"] = pd.to_datetime(
        broker["broker_timestamp"], utc=True
    )

    standard["timestamp"] = standard["timestamp"].dt.floor("s")
    broker["reconstructed_utc"] = (
        broker["reconstructed_utc"].dt.floor("s")
    )

    merged = broker.merge(
        standard,
        left_on="reconstructed_utc",
        right_on="timestamp",
        suffixes=("_broker", "_standard"),
        how="inner",
    )

    print("Broker-time rows:", len(broker))
    print("Standard rows:", len(standard))
    print("Matched timestamps:", len(merged))
    print("Unmatched broker-time rows:", len(broker) - len(merged))
    print("Unmatched standard rows:", len(standard) - len(merged))

    if len(merged) == 0:
        print("NO MATCHES FOUND")
        continue

    for column in OHLC:

        difference = (
            merged[f"{column}_broker"]
            - merged[f"{column}_standard"]
        ).abs()

        exact = (difference < 0.000001).sum()

        print(
            f"{column}: {exact:,} / {len(merged):,} exact matches"
        )

    print(
        "Reconstructed UTC range:",
        merged["reconstructed_utc"].min(),
        "to",
        merged["reconstructed_utc"].max(),
    )

print("\n" + "=" * 100)
print("VALIDATION FINISHED")