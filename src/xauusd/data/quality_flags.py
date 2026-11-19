
import pandas as pd


def flag_low_activity(
    data: pd.DataFrame,
    max_tick_volume: int = 2,
) -> pd.DataFrame:

    required_columns = {
        "open",
        "high",
        "low",
        "close",
        "volume",
    }

    missing = required_columns - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    result = data.copy()

    flat_candle = (
        (result["open"] == result["high"])
        & (result["high"] == result["low"])
        & (result["low"] == result["close"])
    )

    low_volume = (
        result["volume"] <= max_tick_volume
    )

    result["is_flat_candle"] = flat_candle

    result["is_low_volume"] = low_volume

    result["is_low_activity"] = (
        flat_candle & low_volume
    )

    result["quality_flag"] = "normal"

    result.loc[
        result["is_low_activity"],
        "quality_flag"
    ] = "low_activity"

    return result
