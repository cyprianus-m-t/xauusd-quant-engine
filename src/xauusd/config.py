
"""
Configuration Loader
--------------------
Loads project settings from config/settings.yaml.
"""

from pathlib import Path

import yaml


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Configuration file
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.yaml"


def load_config():
    """Load and return project configuration."""

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration file is empty or invalid.")

    return config


if __name__ == "__main__":

    settings = load_config()

    print("\n========== PROJECT CONFIGURATION ==========")
    print("Project:", settings["project"]["name"])
    print("Environment:", settings["project"]["environment"])

    print("\n========== BROKER ==========")
    print("Broker:", settings["broker"]["name"])
    print("Symbol:", settings["broker"]["symbol"])

    print("\n========== DATA TIMEFRAMES ==========")

    for timeframe, details in settings["data"]["timeframes"].items():
        print(f"{timeframe}: {details['years']} years")
