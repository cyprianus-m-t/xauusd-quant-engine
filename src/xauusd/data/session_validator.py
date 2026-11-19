from pathlib import Path

import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parents[3]

CONFIG_FILE = ROOT / "config" / "trading_sessions.yaml"
DATA_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

TIMEFRAME_INTERVALS = {
    "H4": pd.Timedelta(hours=4),
    "H1": pd.Timedelta(hours=1),
    "M15": pd.Timedelta(minutes=15),
    "M5": pd.Timedelta(minutes=5),
}


def load_session_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def identify_gap(previous_time, following_time, patterns):
    previous_clock = previous_time.strftime("%H:%M")
    following_clock = following_time.strftime("%H:%M")

    for pattern in patterns:
        if (
            previous_clock == pattern["previous_candle"]
            and following_clock == pattern["following_candle"]
        ):
            return "unverified_rollover_candidate"

    return "unexplained_candidate"


def audit_timeframe(timeframe, config):
    file_path = DATA_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Missing dataset: {file_path}"
        )

    data = pd.read_csv(file_path)

    if "broker_timestamp" not in data.columns:
        raise ValueError(
            f"{file_path.name} has no broker_timestamp column"
        )

    timestamps = pd.to_datetime(
        data["broker_timestamp"],
        errors="raise"
    )

    if timestamps.isna().any():
        raise ValueError(
            f"{timeframe}: invalid timestamps found"
        )

    if timestamps.duplicated().any():
        raise ValueError(
            f"{timeframe}: duplicate timestamps found"
        )

    if not timestamps.is_monotonic_increasing:
        raise ValueError(
            f"{timeframe}: timestamps are not chronological"
        )

    interval = TIMEFRAME_INTERVALS[timeframe]

    rollover_patterns = config.get(
        "rollover_candidates", {}
    ).get(timeframe, [])

    gaps = []

    for index in range(1, len(timestamps)):
        previous_time = timestamps.iloc[index - 1]
        following_time = timestamps.iloc[index]

        duration = following_time - previous_time

        if duration <= interval or duration > pd.Timedelta(hours=24):
            continue

        classification = identify_gap(
            previous_time,
            following_time,
            rollover_patterns
        )

        gaps.append({
            "timeframe": timeframe,
            "previous_candle": previous_time,
            "following_candle": following_time,
            "gap_duration": str(duration),
            "gap_hours": duration.total_seconds() / 3600,
            "classification": classification,
        })

    return gaps


def run_audit():
    config = load_session_config()

    all_gaps = []

    for timeframe in TIMEFRAME_INTERVALS:
        gaps = audit_timeframe(timeframe, config)
        all_gaps.extend(gaps)

        print(
            f"{timeframe}: {len(gaps)} gaps identified"
        )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORT_DIR / "session_validation_audit.csv"

    report = pd.DataFrame(all_gaps)

    report.to_csv(report_path, index=False)

    print("\nSESSION VALIDATION SUMMARY")
    print("=" * 50)

    if report.empty:
        print("No gaps found within the audit range.")
    else:
        print(
            report["classification"]
            .value_counts()
            .to_string()
        )

    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    run_audit()