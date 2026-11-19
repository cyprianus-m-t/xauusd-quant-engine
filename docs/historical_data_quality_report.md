

\# Historical Data Quality and Integrity Report



\## 1. Project Overview



\*\*Project:\*\* XAUUSD Quantitative Trading Engine

\*\*Broker:\*\* HF Markets (SV) Ltd.

\*\*Trading Platform:\*\* MetaTrader 5

\*\*Instrument:\*\* XAUUSDc

\*\*Environment:\*\* Historical research

This report documents the historical market-data collection, timestamp normalization, trading-session investigation, data-quality checks, and validation results.

The objective is to establish a reliable and traceable historical dataset before implementing technical indicators, strategy logic, and backtesting.



\---

\## 2. Historical Data Collection

Historical OHLC data was collected from MetaTrader 5 using the Python MetaTrader5 integration.



The collector retrieves completed candles and preserves the original broker-time representation.



\### 2.1 Collected Timeframes



| Timeframe | Records Collected | Requested History |

|---|---:|---:|

| MN1 | 66 | 5 years |

| W1 | 292 | 5 years |

| D1 | 1,431 | 5 years |

| H4 | 5,148 | 3 years |

| H1 | 20,592 | 3 years |

| M15 | 54,913 | 2 years |

| M5 | 82,368 | 1 year |

| \*\*Total\*\* | \*\*164,810\*\* | |



Record counts include the collector's additional historical buffer.



\### 2.2 Data Storage



Original broker-time datasets:



`data/raw/`



UTC-normalized datasets:



`data/processed/`



The collection process preserves separate broker-time and UTC datasets rather than overwriting the original timestamps.



\### 2.3 Raw Data Preservation



The original broker-time CSV files are retained as source datasets.



Data-quality flags and audit reports are generated separately.



No automatic gap filling or deletion of low-activity candles is performed.



\---



\## 3. Timestamp Normalization



The project maintains two timestamp representations:



\- Broker-time timestamps.

\- UTC-normalized timestamps.



The current working timezone assumption is:



`Europe/Helsinki`



This timezone is used to interpret broker wall-clock timestamps and convert them to UTC.



\*\*Important limitation:\*\* The historical broker timezone policy has not yet been independently verified for the entire collected period.



The timezone conversion is internally validated, but internal consistency alone does not establish historical timezone correctness.



\### Validation



The timestamp integrity tests check:



\- Timestamp parsing.

\- Missing and invalid timestamps.

\- Chronological ordering.

\- Duplicate timestamps.

\- Broker-time to UTC conversion.

\- Ambiguous and nonexistent local timestamps.



Result: Seven timeframe-specific timestamp tests passed.



\---



\## 4. Broker Trading Sessions



The current XAUUSDc trading-session schedule was recorded from:



MetaTrader 5 → Symbol Specification → Sessions.



Evidence was captured on 19 November 2026.



All times below are broker/server time.



\### 4.1 Trading Sessions



| Day | Trading Start | Trading End |

|---|---:|---:|

| Sunday | Closed | Closed |

| Monday | 01:05 | 24:00 |

| Tuesday | 01:02 | 24:00 |

| Wednesday | 01:02 | 24:00 |

| Thursday | 01:02 | 24:00 |

| Friday | 01:02 | 23:58 |

| Saturday | Closed | Closed |



\### 4.2 Quote Sessions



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



\*\*Historical limitation:\*\* The captured schedule describes the broker's current configuration at the time of observation. It must not be assumed to represent every historical trading session.



\---



\## 5. Intraday Gap Investigation



The project investigated gaps exceeding the expected candle interval across H4, H1, M15, and M5.



The initial investigation identified 1,432 intraday gap records within the audit range.



\### 5.1 Preliminary Classification



| Classification | Records |

|---|---:|

| Regular rollover candidates | 1,382 |

| Special-session candidates | 50 |

| \*\*Total\*\* | \*\*1,432\*\* |



These are provisional classifications based on observed timestamp patterns.



They are not proof that every gap is explained by a verified broker session closure.



\### 5.2 Observed Patterns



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



\### 5.3 Exceptional Sessions



Fifty gaps were extracted for further investigation.



Several occurred on dates associated with US public holidays.



An additional investigation examined the New Year 2025–2026 period.



Some isolated candles had extremely low tick volumes and unchanged OHLC values.



These observations suggest restricted or exceptional market activity, but broker-specific historical holiday schedules have not been independently verified.



\---



\## 6. Low-Activity Candle Investigation



A historical scan identified candles satisfying both conditions:



1\. Open = High = Low = Close.

2\. Tick volume ≤ 2.



\### 6.1 Results



| Timeframe | Flat Candles | Low-Volume Candles | Flagged |

|---|---:|---:|---:|

| H4 | 1 | 3 | 1 |

| H1 | 1 | 3 | 1 |

| M15 | 12 | 14 | 12 |

| M5 | 9 | 15 | 9 |

| \*\*Total\*\* | \*\*23\*\* | \*\*35\*\* | \*\*23\*\* |



The 23 timeframe-specific records represent 14 distinct timestamps.



Some timestamps appear in multiple timeframes.



For example, the observation on 19 June 2026 at 20:00 appears in H4, H1, M15, and M5.



These are not four independent market events.



\### 6.2 New Year Investigation



The 1 January 2026 observations included flat candles with:



\- Tick volume of 1.

\- No OHLC movement.

\- Spread values of 34 or 63 points.



The surrounding records showed a substantial reduction in activity compared with ordinary trading periods.



The evidence is consistent with isolated quote updates during an exceptional market session.



\### 6.3 Quality Flagging Policy



The project uses the following flags:



| Flag | Meaning |

|---|---|

| normal | No identified low-activity condition |

| low\_activity | Flat OHLC and tick volume ≤ 2 |



These flags are descriptive.



They do not automatically indicate corrupted or invalid market data.



Original records are preserved.



\---



\## 7. Automated Quality Validation



The project currently includes automated tests for:



\- Timestamp integrity.

\- Candle-gap diagnostics.

\- Gap-audit report structure.

\- Trading-session configuration.

\- Low-activity flagging.

\- Historical quality-audit counts.

\- Raw dataset preservation.



\### 7.1 Latest Test Results



Full test suite:



`python -m pytest -v`



Result:



\*\*19 passed in 5.93 seconds.\*\*



No test failures were reported.



\### 7.2 Validation Limitations



Passing automated tests does not establish that:



\- Every historical candle was supplied by the broker.

\- Every historical session closure has been identified.

\- The assumed timezone is historically correct.

\- All unusual candles represent valid tradable market conditions.

\- Historical spreads and tick volumes are representative of future conditions.



These limitations must be addressed before relying on backtest results.



\---



\## 8. Generated Audit Reports



The following reports are generated by the project:



| Report | Location |

|---|---|

| Intraday gap audit | `reports/intraday\_gap\_audit.csv` |

| Session validation audit | `reports/session\_validation\_audit.csv` |

| Unexplained gaps | `reports/unexplained\_gaps.csv` |

| Low-activity candles | `reports/low\_activity\_candles.csv` |

| H4 quality audit | `reports/XAUUSDc\_H4\_quality\_audit.csv` |

| H1 quality audit | `reports/XAUUSDc\_H1\_quality\_audit.csv` |

| M15 quality audit | `reports/XAUUSDc\_M15\_quality\_audit.csv` |

| M5 quality audit | `reports/XAUUSDc\_M5\_quality\_audit.csv` |

| Historical quality summary | `reports/historical\_quality\_summary.csv` |



\---



\## 9. Conclusion



The XAUUSD historical data pipeline has established a structured collection and validation foundation across seven timeframes.



The project now preserves broker-time and UTC-normalized datasets, investigates market-session gaps, identifies unusual low-activity candles, and generates separate quality-audit reports.



The automated test suite currently passes all 19 tests.



However, the data-quality process remains ongoing.



Historical broker-session verification, timezone validation, and deeper market-data completeness checks remain important before the dataset is considered fully validated for quantitative backtesting.



The next development stage should build on this foundation without modifying or concealing the original historical observations.
