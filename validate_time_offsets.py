import pandas as pd

old_file = "data/raw/XAUUSDc_M5_broker_time.csv"
new_file = "data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv"

a = pd.read_csv(old_file)
b = pd.read_csv(new_file)

a["timestamp"] = pd.to_datetime(a["timestamp"], utc=True)
b["timestamp"] = pd.to_datetime(b["timestamp"], utc=True)

a = a.set_index("timestamp").sort_index()
b = b.set_index("timestamp").sort_index()

dates = [
    "2025-09-23",
    "2025-10-22",
    "2026-01-26",
    "2026-01-27",
    "2026-01-28",
    "2026-01-29",
    "2026-01-30",
    "2026-02-02",
    "2026-03-23",
    "2026-08-05",
    "2026-11-18",
]

print("CROSS-DATE TIME OFFSET VALIDATION")
print("Positive offset: original at T compared with v2 at T + offset.")
print()

for day in dates:
    start = pd.Timestamp(day, tz="UTC")
    end = start + pd.Timedelta(days=1)

    old = a.loc[
        (a.index >= start) & (a.index < end), "close"
    ]

    candidates = []

    for offset in range(-48, 49):
        shifted_index = old.index + pd.Timedelta(minutes=5 * offset)
        shifted = b["close"].reindex(shifted_index)
        shifted.index = old.index

        pair = pd.concat(
            [old.rename("old"), shifted.rename("v2")],
            axis=1,
        ).dropna()

        if len(pair) >= 100:
            difference = (pair["old"] - pair["v2"]).abs()

            candidates.append({
                "offset": offset,
                "rows": len(pair),
                "correlation": pair["old"].corr(pair["v2"]),
                "median_difference": difference.median(),
                "exact_matches": (difference < 0.000001).sum(),
            })

    if not candidates:
        print(day, "Insufficient matching rows")
        continue

    best = min(
        candidates,
        key=lambda item: (
            item["median_difference"],
            -item["correlation"],
        ),
    )

    plus_24 = next(
        (item for item in candidates if item["offset"] == 24),
        None,
    )

    print(
        f"{day} | "
        f"Best offset: {best['offset']:+d} bars | "
        f"Rows: {best['rows']} | "
        f"Correlation: {best['correlation']:.4f} | "
        f"Median difference: {best['median_difference']:.5f} | "
        f"Exact matches: {best['exact_matches']}"
    )

    if plus_24:
        print(
            f"       +24 baseline | "
            f"Rows: {plus_24['rows']} | "
            f"Median difference: {plus_24['median_difference']:.5f} | "
            f"Exact matches: {plus_24['exact_matches']}"
        )