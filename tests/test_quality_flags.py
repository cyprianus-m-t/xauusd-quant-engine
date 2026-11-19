
import pandas as pd

from src.xauusd.data.quality_flags import flag_low_activity


def test_low_activity_flagging():

    data = pd.DataFrame({
        "open": [4318.00, 4318.00, 4318.00, 4318.00],
        "high": [4318.00, 4318.50, 4318.00, 4318.00],
        "low": [4318.00, 4317.80, 4318.00, 4318.00],
        "close": [4318.00, 4318.20, 4318.00, 4318.00],
        "volume": [1, 1, 10, 2],
    })

    original = data.copy(deep=True)

    result = flag_low_activity(data)

    # Only flat candles with volume <= 2 are flagged.
    assert result["is_low_activity"].tolist() == [
        True, False, False, True
    ]

    assert result["quality_flag"].tolist() == [
        "low_activity",
        "normal",
        "normal",
        "low_activity",
    ]

    # Original input must remain unchanged.
    pd.testing.assert_frame_equal(data, original)

    # Every flagged candle must also be flat and low-volume.
    assert (
        result.loc[
            result["is_low_activity"], "is_flat_candle"
        ].all()
    )

    assert (
        result.loc[
            result["is_low_activity"], "is_low_volume"
        ].all()
    )


if __name__ == "__main__":
    test_low_activity_flagging()
    print("Quality flagging: VALID")
