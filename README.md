\# XAUUSD Quantitative Research Engine



A Python-based quantitative research project focused on historical XAUUSD market data collection, timestamp normalization, trading-session analysis, and systematic data-quality validation.



\*\*Project status:\*\* Historical data infrastructure and quality investigation completed. Strategy research and backtesting are forthcoming.



\---



\## 1. Project Overview



The XAUUSD Quantitative Research Engine is designed to establish a reliable foundation for researching systematic gold trading strategies.



The project prioritizes historical data integrity, reproducibility, and transparent documentation before introducing indicators, strategy rules, or backtesting.



The initial research environment uses MetaTrader 5 historical market data from HF Markets (SV) Ltd., with the broker's gold instrument identified as `XAUUSDc`.



\### Research objectives



\- Collect historical OHLC market data across multiple timeframes.

\- Preserve original broker-time observations.

\- Normalize timestamps into UTC.

\- Investigate market-session gaps and rollover patterns.

\- Identify unusual low-activity candles.

\- Generate reproducible data-quality audit reports.

\- Establish a foundation for systematic strategy research.



\## 2. Technology Stack



| Component | Technology |

|---|---|

| Programming language | Python |

| Market data source | MetaTrader 5 |

| Data analysis | Pandas, NumPy |

| Configuration | YAML |

| Automated testing | Pytest |

| Version control | Git |

| Repository hosting | GitHub |



\## 3. Data Collection



The project collects historical XAUUSDc data across seven timeframes.



| Timeframe | Requested history | Collected records |

|---|---:|---:|

| MN1 | 5 years | 66 |

| W1 | 5 years | 292 |

| D1 | 5 years | 1,431 |

| H4 | 3 years | 5,148 |

| H1 | 3 years | 20,592 |

| M15 | 2 years | 54,913 |

| M5 | 1 year | 82,368 |

| \*\*Total\*\* | | \*\*164,810\*\* |



The collector retrieves completed candles and maintains separate broker-time and UTC-normalized datasets.



Original observations are preserved rather than silently modified to conceal gaps or unusual market activity.



\## 4. Data Integrity and Quality Investigation



The historical data investigation covers several areas.



\### Timestamp integrity



\- Broker-time preservation.

\- UTC normalization.

\- Chronological ordering.

\- Duplicate timestamp detection.

\- Daylight-saving and timezone considerations.

\- Exclusion of forming candles.



The current `Europe/Helsinki` broker-time conversion is a provisional working assumption. Historical broker timezone policy still requires independent verification.



\### Trading-session investigation



The current MetaTrader 5 symbol specification was documented for XAUUSDc.



Historical intraday gaps were investigated to distinguish recurring rollover patterns from unusual session interruptions.



The current broker schedule must not be assumed to represent every historical trading session.



\### Low-activity candle investigation



The research identifies candles with both:



\- No price movement across OHLC values.

\- Very low tick volume.



The audit identified 23 timeframe-specific low-activity observations representing 14 distinct timestamps.



These observations are flagged and preserved rather than automatically deleted or filled.



\## 5. Automated Validation



The project uses Pytest to validate its implemented data-quality checks.



Latest recorded test result:



\*\*23 tests passed, 0 failures.\*\*



The test suite covers:



\- Documentation integrity.

\- Historical quality audit outputs.

\- Candle-gap diagnostics.

\- Low-activity quality flags.

\- Timestamp integrity across seven timeframes.

\- Trading-session configuration.



Passing tests establish that the implemented checks work as expected. They do not independently prove complete historical market-data coverage or verify every historical broker session.



Run the test suite from the project root:



```bash

python -m pytest -v

```



\## 6. Project Structure



```text

xauusd-quant-engine/

│

├── config/

│   ├── settings.yaml

│   └── trading\_sessions.yaml

│

├── data/

│   ├── raw/

│   ├── processed/

│   └── cache/

│

├── docs/

│   ├── broker\_trading\_sessions.md

│   └── historical\_data\_quality\_report.md

│

├── reports/

│   ├── historical\_quality\_summary.csv

│   ├── intraday\_gap\_audit.csv

│   ├── session\_validation\_audit.csv

│   └── ...

│

├── src/

│   └── xauusd/

│       ├── config.py

│       └── data/

│           ├── historical\_collector.py

│           ├── mt5\_connector.py

│           ├── quality\_flags.py

│           └── session\_validator.py

│

├── tests/

│   ├── test\_documentation.py

│   ├── test\_gap\_audit.py

│   ├── test\_historical\_quality\_audit.py

│   ├── test\_missing\_candles.py

│   ├── test\_quality\_flags.py

│   ├── test\_timestamp\_integrity.py

│   └── ...

│

├── .gitignore

└── README.md

```



\## 7. Research Limitations



The project is still under development.



The following limitations remain important:



1\. Historical broker timezone policy requires further verification.

2\. Historical trading-session schedules and holiday closures are not fully verified.

3\. Data completeness requires further investigation.

4\. Rollover and unusual gap classifications remain provisional.

5\. No trading strategy performance has yet been established.

6\. No backtesting or live execution results are claimed.



The research process deliberately avoids presenting unverified assumptions as established market facts.



\## 8. Development Direction



The next stages will build upon the validated data infrastructure:



\- Further historical data verification.

\- Market structure and indicator research.

\- Systematic strategy-rule implementation.

\- Backtesting and performance analysis.

\- Transaction-cost and execution modelling.

\- Robustness testing and out-of-sample research.



Each stage will be developed and validated independently.



\## 9. Disclaimer



This repository is a quantitative research and software engineering project.



It does not constitute financial advice or a recommendation to trade. Historical market data and research results do not guarantee future performance.



\---



\*\*Repository:\*\* \[cyprianus-m-t/xauusd-quant-engine](https://github.com/cyprianus-m-t/xauusd-quant-engine)



\*\*Status:\*\* Active research and development.
