
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT / "config" / "trading_sessions.yaml"


def test_trading_sessions_configuration():

    assert CONFIG_FILE.exists()

    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    assert config["broker"] == "HF Markets (SV) Ltd."
    assert config["symbol"] == "XAUUSDc"

    schedule = config["schedule"]

    expected_days = {
        "Sunday", "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday",
    }

    assert set(schedule.keys()) == expected_days

    assert schedule["Sunday"]["trading"] is None
    assert schedule["Saturday"]["trading"] is None

    assert schedule["Monday"]["trading"]["start"] == "01:05"

    for day in ["Tuesday", "Wednesday", "Thursday", "Friday"]:
        assert schedule[day]["trading"]["start"] == "01:02"

    assert schedule["Friday"]["trading"]["end"] == "23:58"

    historical_policy = config["historical_policy"]

    assert historical_policy[
        "current_schedule_is_historically_verified"
    ] is False

    assert historical_policy["automatic_gap_filling"] is False

    # Validate observed rollover candidates.
    rollover = config["rollover_candidates"]

    assert rollover["status"] == "observed_not_historically_verified"

    expected_patterns = {
        "H1": [("23:00", "01:00"), ("22:00", "00:00")],
        "M15": [("23:45", "01:00"), ("22:45", "00:00")],
        "M5": [("23:55", "01:00"), ("22:55", "00:00")],
    }

    for timeframe, patterns in expected_patterns.items():

        configured = rollover[timeframe]

        actual = [
            (item["previous_candle"], item["following_candle"])
            for item in configured
        ]

        assert actual == patterns


if __name__ == "__main__":
    test_trading_sessions_configuration()
    print("Trading session configuration: VALID")
