from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SOURCE_FILE = ROOT / "reports" / "session_validation_audit.csv"
OUTPUT_FILE = ROOT / "reports" / "unexplained_gaps.csv"


def main():
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(SOURCE_FILE)

    report = pd.read_csv(SOURCE_FILE)

    unexplained = report[
        report["classification"] == "unexplained_candidate"
    ].copy()

    unexplained = unexplained.sort_values(
        ["timeframe", "previous_candle"]
    )

    unexplained.to_csv(OUTPUT_FILE, index=False)

    print("=" * 55)
    print("UNEXPLAINED GAP EXTRACTION")
    print("=" * 55)

    print(f"Records extracted: {len(unexplained)}")

    print("\nBreakdown by timeframe:")

    print(
        unexplained["timeframe"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print(f"\nSaved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()