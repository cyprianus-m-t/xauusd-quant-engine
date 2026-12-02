\# XAUUSD Timestamp Reconstruction and Integrity Audit



\## 1. Audit Overview



\*\*Project:\*\* XAUUSD Quantitative Research Engine

\*\*Broker:\*\* HF Markets (SV) Ltd.

\*\*Platform:\*\* MetaTrader 5

\*\*Instrument:\*\* XAUUSDc

\*\*Audit date:\*\* 2 December 2026

\*\*Environment:\*\* Historical market-data research



This report documents the timestamp reconstruction and integrity investigation performed on the XAUUSD historical datasets.



The objective is to assess whether the collected historical records have consistent UTC timestamps, preserve their original market data, and maintain chronological integrity across all seven timeframes.



This investigation is read-only. Original historical datasets were not modified by the validation procedures.



\---



\## 2. Dataset Coverage



The audit covers seven timeframes.



| Timeframe | Records |

|---|---:|

| MN1 | 66 |

| W1 | 292 |

| D1 | 1,431 |

| H4 | 5,148 |

| H1 | 20,592 |

| M15 | 54,913 |

| M5 | 82,368 |

| \*\*Total\*\* | \*\*164,810\*\* |



The original broker-time datasets are stored in:



`data/raw/`



The corrected UTC datasets are stored in:



`data/corrected\_utc/`



The epoch-v2 directory currently contains:



`data/raw\_epoch\_v2/XAUUSDc\_M5\_mt5\_epoch.csv`



Only M5 has a separate epoch-v2 dataset available for the independent comparison documented in this report.



\---



\## 3. Timestamp Architecture



The historical data uses separate timestamp representations:



| Field | Description |

|---|---|

| `mt5\_time` | Original MetaTrader 5 Unix epoch timestamp, where available |

| `timestamp` | UTC-normalized timestamp |

| `broker\_timestamp` | Broker-local wall-clock timestamp |



The epoch-to-UTC conversion is:



```python

pd.to\_datetime(mt5\_time, unit="s", utc=True)

```



The broker-local timestamp reconstruction uses:



`Europe/Helsinki`



The timezone is currently a working assumption for interpreting broker wall-clock timestamps.



\*\*Important limitation:\*\* Internal agreement with the Europe/Helsinki timezone database does not independently establish that HFM used this timezone throughout the entire historical period.



\---



\## 4. Independent M5 Epoch Comparison



An independent comparison was performed between:



\- `data/raw\_epoch\_v2/XAUUSDc\_M5\_mt5\_epoch.csv`

\- `data/corrected\_utc/XAUUSDc\_M5\_utc\_corrected.csv`



The epoch timestamps were converted directly to UTC and compared with the corrected UTC dataset.



\### 4.1 Results



| Validation | Result |

|---|---:|

| Epoch dataset rows | 82,368 |

| Corrected UTC dataset rows | 82,368 |

| Matching timestamps | 81,953 |

| Epoch-only timestamps | 415 |

| Corrected-only timestamps | 415 |



\### 4.2 OHLC Comparison



| Field | Exact Matches |

|---|---:|

| Open | 81,953 / 81,953 |

| High | 81,953 / 81,953 |

| Low | 81,953 / 81,953 |

| Close | 81,953 / 81,953 |



All overlapping timestamps have exact OHLC agreement.



\### 4.3 Dataset Boundaries



\*\*Epoch dataset:\*\*



\- First UTC timestamp: 2025-09-23 08:00

\- Last UTC timestamp: 2026-11-20 23:50



\*\*Corrected UTC dataset:\*\*



\- First UTC timestamp: 2025-09-19 19:25

\- Last UTC timestamp: 2026-11-19 12:15



The 415 unmatched records on each side are associated with different dataset boundaries.



The comparison establishes exact agreement across the common timestamps. It does not establish historical completeness or explain the different collection boundaries.



\---



\## 5. All-Timeframe Timezone Offset Validation



A row-by-row validation compared the stored broker-time offset against the corresponding Europe/Helsinki timezone database offset.



\### 5.1 Results



| Timeframe | Rows Checked | Offset Mismatches |

|---|---:|---:|

| M5 | 82,368 | 0 |

| M15 | 54,913 | 0 |

| H1 | 20,592 | 0 |

| H4 | 5,148 | 0 |

| D1 | 1,431 | 0 |

| W1 | 292 | 0 |

| MN1 | 66 | 0 |

| \*\*Total\*\* | \*\*164,810\*\* | \*\*0\*\* |



\*\*Result:\*\* All 164,810 rows matched the expected Europe/Helsinki offsets.



\### 5.2 Observed Offset Distribution



| Timeframe | UTC+2 | UTC+3 |

|---|---:|---:|

| M5 | 34,717 | 47,651 |

| M15 | 21,444 | 33,469 |

| H1 | 7,812 | 12,780 |

| H4 | 2,050 | 3,098 |

| D1 | 549 | 882 |

| W1 | 110 | 182 |

| MN1 | 25 | 41 |

| \*\*Total\*\* | \*\*66,707\*\* | \*\*98,103\*\* |



The observed offset distribution is consistent with the seasonal UTC+2 and UTC+3 offsets in the selected timezone model.



This is an internal consistency result, not independent historical confirmation of the broker's server timezone.



\---



\## 6. All-Timeframe Timestamp Integrity



The consolidated integrity audit checked reconstructed timestamps across all seven timeframes.



\### 6.1 Results



| Timeframe | Rows | Duplicate Timestamps | Chronologically Ordered | Invalid OHLC |

|---|---:|---:|---|---:|

| M5 | 82,368 | 0 | Yes | 0 |

| M15 | 54,913 | 0 | Yes | 0 |

| H1 | 20,592 | 0 | Yes | 0 |

| H4 | 5,148 | 0 | Yes | 0 |

| D1 | 1,431 | 0 | Yes | 0 |

| W1 | 292 | 0 | Yes | 0 |

| MN1 | 66 | 0 | Yes | 0 |

| \*\*Total\*\* | \*\*164,810\*\* | \*\*0\*\* | \*\*Yes\*\* | \*\*0\*\* |



The audit found:



\- No duplicate reconstructed timestamps.

\- All datasets chronologically ordered.

\- No invalid OHLC rows.

\- Only UTC+2 and UTC+3 stored offsets.



\---



\## 7. Corrected UTC Dataset Validation



The existing validation script:



`validate\_corrected\_utc\_datasets.py`



was executed against all seven corrected UTC datasets.



The following checks passed for every timeframe:



1\. Row count preserved.

2\. UTC timestamps correct according to the reconstruction.

3\. Other columns unchanged.

4\. No duplicate timestamps.

5\. Chronological ordering preserved.



\### 7.1 Results



| Timeframe | Rows | Failed Checks |

|---|---:|---:|

| M5 | 82,368 | 0 |

| M15 | 54,913 | 0 |

| H1 | 20,592 | 0 |

| H4 | 5,148 | 0 |

| D1 | 1,431 | 0 |

| W1 | 292 | 0 |

| MN1 | 66 | 0 |

| \*\*Total\*\* | \*\*164,810\*\* | \*\*0\*\* |



\*\*Final validation output:\*\*



`TOTAL FAILED CHECKS: 0`



`RESULT: ALL VALIDATION CHECKS PASSED`



\---



\## 8. Audit Scripts



The following existing scripts were used:



| Script | Purpose |

|---|---|

| `audit\_epoch\_timestamp\_reconstruction.py` | M5 epoch and corrected UTC comparison |

| `validate\_helsinki\_offsets.py` | Row-by-row timezone offset validation |

| `audit\_all\_timeframe\_integrity.py` | Duplicate, chronological and OHLC checks |

| `validate\_corrected\_utc\_datasets.py` | Corrected dataset preservation and integrity |



These scripts operate on existing datasets and produce validation results without requiring historical data modification.



\---



\## 9. Confirmed Findings and Limitations



\### 9.1 Confirmed by the Completed Audits



\- All seven corrected UTC datasets contain 164,810 records in total.

\- All seven datasets preserve their respective source row counts.

\- All corrected datasets pass the five structural validation checks.

\- No duplicate reconstructed timestamps were found.

\- All datasets are chronologically ordered.

\- No invalid OHLC rows were detected.

\- All 164,810 broker-time records match the selected Helsinki timezone offset model.

\- The 81,953 overlapping M5 epoch timestamps have exact OHLC agreement.



\### 9.2 Remaining Limitations



The following points remain unresolved:



1\. Historical HFM server timezone settings have not been independently verified for the entire collection period.

2\. Independent epoch comparisons have not yet been performed for MN1, W1, D1, H4, H1 and M15.

3\. Exact historical market-data completeness has not been established.

4\. Historical missing candles and exceptional market closures require separate session-level investigation.

5\. Internal timestamp consistency does not prove that every recorded candle represents a normal or tradable market condition.



These limitations must remain visible in future research and backtesting documentation.



\---



\## 10. Conclusion



The XAUUSD historical timestamp reconstruction and structural integrity investigation has produced consistent results across all seven timeframes.



A total of 164,810 records passed the all-timeframe timezone offset and structural integrity checks.



The corrected UTC datasets also passed all five preservation and integrity checks, with zero failed checks.



The independent M5 epoch comparison confirmed exact OHLC agreement across 81,953 overlapping timestamps.



The evidence supports the integrity and internal consistency of the current reconstructed datasets under the selected Europe/Helsinki timezone model.



However, independent epoch verification of the other six timeframes, historical broker timezone confirmation and complete market-session coverage remain outstanding.



The datasets are suitable for continued controlled quantitative research and further validation. They should not yet be described as fully verified historical market data.



\*\*Audit status:\*\* Structural and timestamp consistency checks passed; historical timezone and completeness verification remain open.
