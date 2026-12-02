# Historical Data Quality and Integrity Report

## 1. Project Overview

**Project:** XAUUSD Quantitative Trading Engine
**Broker:** HF Markets (SV) Ltd.
**Trading Platform:** MetaTrader 5
**Instrument:** XAUUSDc
**Environment:** Historical research
**Report updated:** 2 December 2026

This report documents the historical market-data collection, timestamp normalization, trading-session investigation, data-quality checks, and validation results.

The objective is to establish a reliable and traceable historical dataset before implementing technical indicators, strategy logic, and backtesting.

---

## 2. Historical Data Collection

Historical OHLC data was collected from MetaTrader 5 using the Python MetaTrader5 integration.

The collector retrieves completed candles and preserves the original broker-time representation.

### 2.1 Collected Timeframes

| Timeframe | Records Collected | Requested History |
|---|---:|---:|
| MN1 | 66 | 5 years |
| W1 | 292 | 5 years |
| D1 | 1,431 | 5 years |
| H4 | 5,148 | 3 years |
| H1 | 20,592 | 3 years |
| M15 | 54,913 | 2 years |
| M5 | 82,368 | 1 year |
| **Total** | **164,810** | |

Record counts include the collector's additional historical buffer.

### 2.2 Data Storage

Original broker-time datasets:

`data/raw/`

UTC-normalized datasets:

`data/processed/`

Corrected UTC datasets used in the timestamp reconstruction investigation:

`data/corrected_utc/`

Epoch-v2 M5 dataset:

`data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv`

The collection and validation processes preserve separate timestamp representations rather than overwriting original historical observations.

### 2.3 Raw Data Preservation

The original broker-time CSV files are retained as source datasets.

Data-quality flags and audit reports are generated separately.

No automatic gap filling or deletion of low-activity candles is performed.

---

## 3. Timestamp Normalization and Reconstruction

The project maintains separate timestamp representations:

- Broker-time timestamps.
- UTC-normalized timestamps.
- Original MT5 Unix epoch timestamps, where available.

The current working timezone assumption is:

`Europe/Helsinki`

This timezone is used to interpret broker wall-clock timestamps and convert them to UTC.

**Important limitation:** The historical broker timezone policy has not yet been independently verified for the entire collected period.

Timezone conversion consistency does not independently establish historical broker timezone correctness.

### 3.1 Timestamp Integrity Tests

The timestamp integrity tests check:

- Timestamp parsing.
- Missing and invalid timestamps.
- Chronological ordering.
- Duplicate timestamps.
- Broker-time to UTC conversion.
- Ambiguous and nonexistent local timestamps.

The existing timestamp test suite has previously passed its recorded timeframe-specific tests.

### 3.2 Independent M5 Epoch Comparison

An independent comparison was performed between:

- `data/raw_epoch_v2/XAUUSDc_M5_mt5_epoch.csv`
- `data/corrected_utc/XAUUSDc_M5_utc_corrected.csv`

The original Unix epoch timestamps were converted directly to UTC and compared against the corrected UTC dataset.

**Results:**

| Validation | Result |
|---|---:|
| Epoch dataset rows | 82,368 |
| Corrected UTC dataset rows | 82,368 |
| Matching timestamps | 81,953 |
| Epoch-only timestamps | 415 |
| Corrected-only timestamps | 415 |

**OHLC exact comparison:**

| Field | Exact Matches |
|---|---:|
| Open | 81,953 / 81,953 |
| High | 81,953 / 81,953 |
| Low | 81,953 / 81,953 |
| Close | 81,953 / 81,953 |

All overlapping timestamps have exact OHLC agreement.

The datasets have different collection boundaries:

**Epoch dataset:**
- First UTC timestamp: 2025-09-23 08:00
- Last UTC timestamp: 2026-11-20 23:50

**Corrected UTC dataset:**
- First UTC timestamp: 2025-09-19 19:25
- Last UTC timestamp: 2026-11-19 12:15

The 415 unmatched records on each side are associated with different dataset boundaries.

This comparison confirms exact agreement across the overlapping timestamps. It does not establish complete historical coverage.

### 3.3 All-Timeframe Helsinki Offset Validation

A row-by-row validation compared the stored broker-time offsets against the corresponding `Europe/Helsinki` timezone database offsets.

| Timeframe | Rows Checked | Offset Mismatches |
|---|---:|---:|
| M5 | 82,368 | 0 |
| M15 | 54,913 | 0 |
| H1 | 20,592 | 0 |
| H4 | 5,148 | 0 |
| D1 | 1,431 | 0 |
| W1 | 292 | 0 |
| MN1 | 66 | 0 |
| **Total** | **164,810** | **0** |

**Result:** All 164,810 rows matched the expected `Europe/Helsinki` offsets.

The observed offset distribution was:

| Timeframe | UTC+2 | UTC+3 |
|---|---:|---:|
| M5 | 34,717 | 47,651 |
| M15 | 21,444 | 33,469 |
| H1 | 7,812 | 12,780 |
| H4 | 2,050 | 3,098 |
| D1 | 549 | 882 |
| W1 | 110 | 182 |
| MN1 | 25 | 41 |
| **Total** | **66,707** | **98,103** |

The distribution is consistent with the seasonal UTC+2 and UTC+3 offsets in the selected timezone model.

This establishes internal consistency, not independent historical confirmation of the broker's server timezone.

### 3.4 All-Timeframe Timestamp Integrity

The consolidated integrity audit examined reconstructed timestamps across all seven timeframes.

| Timeframe | Rows | Duplicate Timestamps | Chronologically Ordered | Invalid OHLC |
|---|---:|---:|---|---:|
| M5 | 82,368 | 0 | Yes | 0 |
| M15 | 54,913 | 0 | Yes | 0 |
| H1 | 20,592 | 0 | Yes | 0 |
| H4 | 5,148 | 0 | Yes | 0 |
| D1 | 1,431 | 0 | Yes | 0 |
| W1 | 292 | 0 | Yes | 0 |
| MN1 | 66 | 0 | Yes | 0 |
| **Total** | **164,810** | **0** | **Yes** | **0** |

The audit found:

- No duplicate reconstructed timestamps.
- All datasets chronologically ordered.
- No invalid OHLC rows.
- Only UTC+2 and UTC+3 stored offsets.

### 3.5 Corrected UTC Dataset Validation

The existing validation script:

`validate_corrected_utc_datasets.py`

was executed against all seven corrected UTC datasets.

The following checks passed for every timeframe:

1. Row count preserved.
2. UTC timestamps correct according to the reconstruction.
3. Other columns unchanged.
4. No duplicate timestamps.
5. Chronological ordering preserved.

| Timeframe | Rows | Failed Checks |
|---|---:|---:|
| M5 | 82,368 | 0 |
| M15 | 54,913 | 0 |
| H1 | 20,592 | 0 |
| H4 | 5,148 | 0 |
| D1 | 1,431 | 0 |
| W1 | 292 | 0 |
| MN1 | 66 | 0 |
| **Total** | **164,810** | **0** |

Final validation output:

`TOTAL FAILED CHECKS: 0`

`RESULT: ALL VALIDATION CHECKS PASSED`

### 3.6 Timestamp Reconstruction Assessment

The completed audits establish:

- Internal timestamp consistency across all seven timeframes.
- Zero timezone offset mismatches against the selected timezone model.
- Zero duplicate reconstructed timestamps.
- Chronological ordering across all seven datasets.
- Zero invalid OHLC rows.
- Exact OHLC agreement across 81,953 overlapping M5 epoch timestamps.
- Preservation of row counts and non-timestamp data in the corrected UTC datasets.

Independent epoch verification remains outstanding for MN1, W1, D1, H4, H1 and M15.

The historical HFM server timezone assumption also remains subject to independent confirmation.

The detailed results are documented in:

`reports/epoch_v2/timestamp_reconstruction_audit.md`

---

## 4. Broker Trading Sessions

The current XAUUSDc trading-session schedule was recorded from:

MetaTrader 5 → Symbol Specification → Sessions.

Evidence was captured on 19 November 2026.

All times below are broker/server time.

### 4.1 Trading Sessions

| Day | Trading Start | Trading End |
|---|---:|---:|
| Sunday | Closed | Closed |
| Monday | 01:05 | 24:00 |
| Tuesday | 01:02 | 24:00 |
| Wednesday | 01:02 | 24:00 |
| Thursday | 01:02 | 24:00 |
| Friday | 01:02 | 23:58 |
| Saturday | Closed | Closed |

### 4.2 Quote Sessions

| Day | Quote Start | Quote End |
|---|---:|---:|
| Sunday | Closed | Closed |
| Monday | 01:01 | 24:00 |
| Tuesday | 01:01 | 24:00 |
| Wednesday | 01:01 | 24:00 |
| Thursday | 01:01 | 24:00 |
| Friday | 01:01 | 24:00 |
| Saturday | Closed | Closed |

Quote availability and trading availability are not identical.

**Historical limitation:** The captured schedule describes the broker's configuration at the time of observation. It must not be assumed to represent every historical trading session.

---

## 5. Intraday Gap Investigation

The project investigated gaps exceeding the expected candle interval across H4, H1, M15, and M5.

The initial investigation identified 1,432 intraday gap records within the audit range.

### 5.1 Preliminary Classification

| Classification | Records |
|---|---:|
| Regular rollover candidates | 1,382 |
| Special-session candidates | 50 |
| **Total** | **1,432** |

These are provisional classifications based on observed timestamp patterns.

They are not proof that every gap is explained by a verified broker session closure.

### 5.2 Observed Patterns

Recurring daily transitions included:

| Timeframe | Previous Candle | Following Candle |
|---|---|---|
| H1 | 23:00 | 01:00 |
| H1 | 22:00 | 00:00 |
| M15 | 23:45 | 01:00 |
| M15 | 22:45 | 00:00 |
| M5 | 23:55 | 01:00 |
| M5 | 22:55 | 00:00 |

These patterns support the existence of recurring daily market breaks.

### 5.3 Exceptional Sessions

Fifty gaps were extracted for further investigation.

Several occurred on dates associated with US public holidays.

An additional investigation examined the New Year 2025–2026 period.

Some isolated candles had extremely low tick volumes and unchanged OHLC values.

These observations suggest restricted or exceptional market activity, but broker-specific historical holiday schedules have not been independently verified.

---

## 6. Low-Activity Candle Investigation

A historical scan identified candles satisfying both conditions:

1. Open = High = Low = Close.
2. Tick volume ≤ 2.

### 6.1 Results

| Timeframe | Flat Candles | Low-Volume Candles | Flagged |
|---|---:|---:|---:|
| H4 | 1 | 3 | 1 |
| H1 | 1 | 3 | 1 |
| M15 | 12 | 14 | 12 |
| M5 | 9 | 15 | 9 |
| **Total** | **23** | **35** | **23** |

The 23 timeframe-specific records represent 14 distinct timestamps.

Some timestamps appear in multiple timeframes.

For example, the observation on 19 June 2026 at 20:00 appears in H4, H1, M15, and M5.

These are not four independent market events.

### 6.2 New Year Investigation

The 1 January 2026 observations included flat candles with:

- Tick volume of 1.
- No OHLC movement.
- Spread values of 34 or 63 points.

The surrounding records showed a substantial reduction in activity compared with ordinary trading periods.

The evidence is consistent with isolated quote updates during an exceptional market session.

### 6.3 Quality Flagging Policy

The project uses the following flags:

| Flag | Meaning |
|---|---|
| normal | No identified low-activity condition |
| low_activity | Flat OHLC and tick volume ≤ 2 |

These flags are descriptive.

They do not automatically indicate corrupted or invalid market data.

Original records are preserved.

---

## 7. Automated Quality Validation

The project currently includes automated tests for:

- Timestamp integrity.
- Candle-gap diagnostics.
- Gap-audit report structure.
- Trading-session configuration.
- Low-activity flagging.
- Historical quality-audit counts.
- Raw dataset preservation.

### 7.1 Previously Recorded Test Results

Full test suite:

`python -m pytest -v`

Previously recorded result:

**19 passed in 5.93 seconds.**

The timestamp reconstruction and integrity scripts documented in Section 3 are separate audit procedures and their results should not be confused with pytest test counts.

### 7.2 Validation Limitations

Passing automated tests and data-integrity audits does not establish that:

- Every historical candle was supplied by the broker.
- Every historical session closure has been identified.
- The assumed timezone is historically correct.
- All unusual candles represent valid tradable market conditions.
- Historical spreads and tick volumes are representative of future conditions.

These limitations must be addressed before relying on backtest results.

---

## 8. Generated Audit Reports

The following reports are generated by the project:

| Report | Location |
|---|---|
| Intraday gap audit | `reports/intraday_gap_audit.csv` |
| Session validation audit | `reports/session_validation_audit.csv` |
| Unexplained gaps | `reports/unexplained_gaps.csv` |
| Low-activity candles | `reports/low_activity_candles.csv` |
| H4 quality audit | `reports/XAUUSDc_H4_quality_audit.csv` |
| H1 quality audit | `reports/XAUUSDc_H1_quality_audit.csv` |
| M15 quality audit | `reports/XAUUSDc_M15_quality_audit.csv` |
| M5 quality audit | `reports/XAUUSDc_M5_quality_audit.csv` |
| Historical quality summary | `reports/historical_quality_summary.csv` |
| Timestamp reconstruction audit | `reports/epoch_v2/timestamp_reconstruction_audit.md` |

---

## 9. Conclusion

The XAUUSD historical data pipeline has established a structured collection and validation foundation across seven timeframes.

The project preserves broker-time and UTC-normalized datasets, investigates market-session gaps, identifies unusual low-activity candles, and generates separate quality-audit reports.

The timestamp reconstruction investigation covered 164,810 records across MN1, W1, D1, H4, H1, M15 and M5.

All seven timeframes passed the documented structural integrity checks. All 164,810 records matched the selected Europe/Helsinki timezone offset model, with zero offset mismatches.

The independent M5 epoch comparison also confirmed exact OHLC agreement across 81,953 overlapping timestamps.

These results support the internal consistency of the current historical datasets under the selected timezone model.

However, the data-quality process remains ongoing.

Independent epoch verification for the other six timeframes, historical broker timezone confirmation, and deeper market-data completeness checks remain important before the dataset is considered fully verified for quantitative backtesting.

The next development stage should build on this foundation without modifying or concealing the original historical observations.

**Overall status:** Structural and timestamp consistency checks passed. Historical timezone confirmation and market-data completeness verification remain open.
