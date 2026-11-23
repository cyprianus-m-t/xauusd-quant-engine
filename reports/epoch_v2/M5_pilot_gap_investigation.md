\# XAUUSD M5 Pilot — Historical Gap Investigation



\## 1. Investigation overview



This document records the historical gap investigation performed on the new epoch-preserving XAUUSD M5 pilot dataset.



The purpose is to distinguish recurring trading-session boundaries from unusual timestamp interruptions and low-activity candle records.



The investigation is diagnostic. It does not modify, delete, interpolate, or manufacture historical market data.



\## 2. Dataset details



| Property | Value |

|---|---|

| Instrument | XAUUSDc |

| Timeframe | M5 |

| Collection target | 1-year trading-bar target |

| Requested bars | 82,368 |

| Collected bars | 82,368 |

| First UTC timestamp | 2025-09-23 08:00 |

| Last UTC timestamp | 2026-11-20 23:50 |

| Duplicate timestamps | 0 |

| Invalid OHLC records | 0 |

| Raw dataset | `data/raw\_epoch\_v2/XAUUSDc\_M5\_mt5\_epoch.csv` |

| Processed dataset | `data/processed\_utc\_v2/XAUUSDc\_M5\_utc.csv` |



\*\*Coverage qualification:\*\* The collection requested 82,368 bars using a trading-bar estimate. It is not an exact 365-calendar-day dataset. The actual observed UTC coverage is recorded above and must be used when describing this dataset.



The raw and processed datasets were independently checked. Both contained 82,368 records, with matching data and correctly derived UTC timestamps.



\## 3. Gap inspection methodology



The expected M5 interval is five minutes.



A gap was identified whenever the difference between consecutive UTC timestamps exceeded five minutes.



The inspection used the canonical UTC `timestamp` column. Broker-local timestamps were retained as supporting information, not used as the primary time reference.



No assumption was made that every interval longer than five minutes represents missing data. Trading-session boundaries, weekends, holidays, and broker-specific interruptions can all produce legitimate discontinuities.



\## 4. Gap inspection results



A total of \*\*301 intervals greater than five minutes\*\* were identified.



\### 4.1 Recurring daily session boundaries



There were 231 gaps with a duration of 1 hour and 5 minutes.



They consisted of two recurring timestamp patterns:



| Previous candle (UTC) | Following candle (UTC) | Count |

|---|---|---:|

| 23:55 | 01:00 next day | 211 |

| 22:55 | 00:00 next day | 20 |

| \*\*Total\*\* | | \*\*231\*\* |



The 23:55-to-01:00 pattern is the dominant daily boundary in this dataset.



The alternative 22:55-to-00:00 pattern appeared in five-day clusters:



\- 27–30 October 2025

\- 9–12 March 2026

\- 16–19 March 2026

\- 23–26 March 2026

\- 26–29 October 2026



These patterns may reflect changes in the instrument's trading schedule or temporary session arrangements. Their exact cause has not been confirmed using official broker trading-hour records.



\### 4.2 Other gap durations



The remaining 70 gaps had the following duration distribution:



| Gap duration | Count |

|---|---:|

| 1 hour 55 minutes | 1 |

| 3 hours 30 minutes | 5 |

| 7 hours 30 minutes | 1 |

| 19 hours 25 minutes | 1 |

| 1 day 1 hour 5 minutes | 1 |

| 1 day 4 hours 15 minutes | 1 |

| 2 days 5 minutes | 3 |

| 2 days 1 hour 5 minutes | 50 |

| 2 days 2 hours 5 minutes | 3 |

| 2 days 3 hours 20 minutes | 1 |

| 2 days 5 hours | 2 |

| 3 days 1 hour 5 minutes | 1 |

| \*\*Total\*\* | \*\*70\*\* |



Many of these intervals are consistent with weekend or extended market closures. However, duration alone does not prove the reason for a particular interruption.



\## 5. Investigation of 11 non-standard intervals



Eleven intervals were selected for closer inspection. The selection excluded Friday-to-Monday intervals from the detailed weekday/intraday review.



The candle immediately before and after each gap was compared.



| Gap start (UTC) | Following candle (UTC) | Duration |

|---|---|---|

| 2025-09-30 23:55 | 2025-10-02 01:00 | 25h 05m |

| 2025-11-27 21:30 | 2025-11-28 01:00 | 3h 30m |

| 2025-12-24 20:45 | 2025-12-26 01:00 | 28h 15m |

| 2025-12-31 20:00 | 2026-01-01 15:25 | 19h 25m |

| 2026-01-01 15:30 | 2026-01-01 17:25 | 1h 55m |

| 2026-01-01 17:30 | 2026-01-02 01:00 | 7h 30m |

| 2026-01-19 21:30 | 2026-01-20 01:00 | 3h 30m |

| 2026-02-16 21:30 | 2026-02-17 01:00 | 3h 30m |

| 2026-04-02 23:55 | 2026-04-06 01:00 | 3d 1h 05m |

| 2026-05-25 21:30 | 2026-05-26 01:00 | 3h 30m |

| 2026-09-07 21:30 | 2026-09-08 01:00 | 3h 30m |



\### 5.1 Low-activity candles



Several intervals were preceded by flat or nearly flat candles.



The relevant observations include:



\- 27 November 2025: OHLC values were identical, with volume 1.

\- 24 December 2025: OHLC values were identical, with volume 1.

\- 1 January 2026: multiple flat candles appeared at 15:25, 15:30, 17:25 and 17:30 UTC.

\- 16 February 2026: OHLC values were identical, with volume 1.

\- 25 May 2026: OHLC values were identical, with volume 1.

\- 7 September 2026: the candle had a very narrow 0.01 price range and volume 2.



These records also had zero real volume.



The combination of flat or nearly flat OHLC, very low tick volume, and subsequent timestamp interruptions suggests low-activity or residual records. The underlying broker-side mechanism has not been established.



\### 5.2 The 1 January 2026 sequence



The following records deserve separate attention:



| UTC timestamp | Open | High | Low | Close | Volume | Spread points |

|---|---:|---:|---:|---:|---:|---:|

| 15:25 | 4318.00 | 4318.00 | 4318.00 | 4318.00 | 1 | 63 |

| 15:30 | 4318.14 | 4318.14 | 4318.14 | 4318.14 | 1 | 34 |

| 17:25 | 4318.00 | 4318.00 | 4318.00 | 4318.00 | 1 | 63 |

| 17:30 | 4318.14 | 4318.14 | 4318.14 | 4318.14 | 1 | 34 |



All four records had zero real volume.



The repeated prices and flat OHLC values are inconsistent with ordinary active five-minute price movement. This sequence should remain flagged for further investigation.



It must not be interpreted as proof that the broker deliberately generated placeholder candles.



\## 6. Low-activity quality audit



The separate historical quality audit identified:



| Measure | Result |

|---|---:|

| Total M5 records | 82,368 |

| Flat candles | 9 |

| Low-volume candles | 15 |

| Low-activity records | 9 |



The flat-candle, low-volume, and low-activity categories can overlap. Their counts must not be added together as if they represented independent records.



The nine low-activity records were retained in the dataset.



\## 7. Timezone considerations



The canonical timestamp is derived from the original MT5 epoch value and represented in UTC.



The broker timestamp is a supporting representation calculated using the configured `Europe/Helsinki` timezone assumption.



Observed broker-to-UTC offsets include UTC+2 and UTC+3. This is consistent with seasonal timezone conversion, but the broker's historical server-time policy has not been independently verified.



All gap calculations in this investigation use UTC.



\## 8. Provisional classification



| Observation | Classification | Confidence |

|---|---|---|

| Recurring 23:55-to-01:00 gaps | Regular session-boundary candidates | High confidence in recurring pattern; cause unconfirmed |

| Recurring 22:55-to-00:00 gaps | Alternative session-boundary candidates | High confidence in recurring pattern; cause unconfirmed |

| Friday-to-Monday intervals | Weekend closure candidates | High confidence in recurring pattern; broker schedule unverified |

| Flat candles before several interruptions | Low-activity observations | High confidence in recorded OHLC/volume properties |

| 1 January 2026 sequence | Unusual low-activity sequence | High confidence in observed values; cause unconfirmed |

| 30 September–2 October 2025 | Unexplained weekday interruption | Requires further investigation |

| Other holiday-period interruptions | Possible holiday or special-session closures | Provisional |



\## 9. Data handling decisions



The following controls apply:



1\. Preserve the original MT5 epoch values.

2\. Use UTC as the canonical timestamp.

3\. Retain broker timestamps as supporting metadata.

4\. Do not delete low-activity candles automatically.

5\. Do not fill session breaks or unexplained gaps with synthetic candles.

6\. Keep candle-quality flags separate from timestamp-gap classifications.

7\. Record uncertain classifications as provisional.

8\. Preserve original datasets and reports when producing future versions.



\## 10. Outstanding questions



The following items remain unresolved:



\- What were the broker's actual historical XAUUSDc trading hours during the observed periods?

\- Why did the alternative 22:55-to-00:00 daily boundary appear in the identified clusters?

\- What caused the 30 September–2 October 2025 interruption?

\- What mechanism produced the flat, low-volume candles during the holiday periods?

\- Does the broker provide historical instrument-session metadata that can independently validate these classifications?



These questions should be addressed before treating all unusual gaps as confirmed market closures or data defects.



\## 11. Conclusion



The M5 pilot contains 82,368 chronologically ordered records with no duplicate timestamps or invalid OHLC records identified during validation.



The gap investigation found 301 intervals exceeding the expected five-minute spacing. Most are consistent with recurring daily session boundaries and weekend closure patterns. A smaller group of unusual intervals requires further investigation.



Nine low-activity records were identified by the separate quality audit. Several were associated with flat or nearly flat candles and subsequent trading interruptions.



The dataset remains unchanged. No records were deleted, corrected, interpolated, or artificially generated.



\*\*Investigation status:\*\* Initial M5 gap and low-activity investigation completed. Broker-session verification remains outstanding.



\*\*Scope:\*\* Historical data research and quality assessment only. This document does not authorize or describe live trading or order execution.