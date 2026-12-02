\# XAUUSD Quant Engine — Strategy Specification



\*\*Status:\*\* Research specification — initial draft  

\*\*Project:\*\* `xauusd-quant-engine`  

\*\*Instrument:\*\* HF Markets XAUUSDc  

\*\*Purpose:\*\* Quantitative research, strategy evaluation and historical backtesting  

\*\*Execution status:\*\* Research only; no live trading



\---



\## 1. Research Objectives



Develop and evaluate a systematic XAUUSD strategy built around:



1\. Higher-timeframe directional bias.

2\. A fixed mathematical price grid.

3\. Market structure and structural breaks.

4\. Liquidity pools and liquidity sweeps.

5\. Time-of-day and trading-session behaviour.

6\. Lower-timeframe setup and entry confirmation.

7\. Grid-to-grid take-profit objectives.

8\. Multiple stop-loss models.

9\. Dynamic percentage-based position sizing.

10\. Realistic historical backtesting.



The research must establish whether these components provide measurable value individually and in combination.



No strategy component should be considered profitable or effective until supported by out-of-sample testing.



\## 2. Data and Time Integrity



\### 2.1 Data requirements



The engine must use the existing historical datasets and audit infrastructure.



Required timeframes:



\- MN1 — monthly context

\- W1 — weekly context

\- D1 — primary directional analysis

\- H4 — directional confirmation

\- H1 — supporting structure

\- M15 — setup identification

\- M5 — entry execution



\### 2.2 Timestamp policy



\- Store canonical timestamps in UTC.

\- Convert UTC timestamps into named timezones only when classifying sessions or calendar periods.

\- Preserve original raw datasets.

\- Never silently overwrite source data.

\- Exclude forming candles from closed-candle analysis.

\- Ensure multi-timeframe calculations use only information available at the simulated decision time.

\- Prevent look-ahead bias in every indicator, swing, signal and backtest calculation.



The reconstructed broker timezone of `Europe/Helsinki` remains provisional. It must not be treated as independently confirmed broker documentation.



\### 2.3 Data validation



Before strategy testing, validate:



\- Timestamp integrity and chronological ordering.

\- Duplicate timestamps.

\- Missing candles and exceptional gaps.

\- OHLC consistency.

\- Spread and volume fields.

\- Multi-timeframe alignment.

\- Session and calendar boundary handling.



\## 3. Timeframe Hierarchy and Directional Bias



\### 3.1 Authority



| Timeframe | Responsibility |

|---|---|

| MN1 | Monthly context and major reference levels |

| D1 | Primary directional authority |

| H4 | Confirms or challenges D1 direction |

| H1 | Supporting market-structure analysis |

| M15 | Setup identification and confirmation |

| M5 | Entry-trigger analysis |



\### 3.2 Directional rules



D1 determines the primary directional bias.



\- Bullish D1 structure: primary bullish bias.

\- Bearish D1 structure: primary bearish bias.

\- Unclear or mixed D1 structure: neutral bias.



H4 does not independently reverse the D1 bias.



| D1 | H4 | Combined interpretation |

|---|---|---|

| Bullish | Bullish | Bullish, confirmed |

| Bullish | Neutral | Bullish, not confirmed |

| Bullish | Bearish | Bullish, conflicting |

| Bearish | Bearish | Bearish, confirmed |

| Bearish | Neutral | Bearish, not confirmed |

| Bearish | Bullish | Bearish, conflicting |

| Neutral | Any | Neutral |



Conflicting conditions must be recorded and evaluated rather than silently ignored.



\### 3.3 Open-price reference levels



Track actual historical candle-open prices:



\- Monthly open: first traded price of the new calendar month.

\- Weekly open: first traded price of the new trading week.

\- Daily open: first traded price of the new trading day.



Monthly open is referenced in D1 analysis, weekly open in H4 analysis, and daily open as an additional reference.



The exact calendar and candle-boundary definitions must be verified against the broker's historical data. Do not assume that calendar boundaries and broker candle boundaries are identical.



\## 4. Fixed Mathematical Price Grid



\### 4.1 Anchor and spacing



The grid is anchored permanently at \*\*$4,000.00\*\*.



It extends mathematically above and below the anchor.



| Grid class | Spacing |

|---|---:|

| Major | $125.00 |

| Intermediate | $62.50 |

| Fine | $31.25 |



Examples:



\- $4,000.00

\- $4,031.25

\- $4,062.50

\- $4,125.00

\- $4,250.00



The grid must be generated mathematically rather than manually maintained or shifted with market price.



\### 4.2 Trading-location principle



Grid levels are the primary price locations the research aims to trade.



The system must evaluate how price behaves when approaching, entering, leaving and revisiting these levels.



A grid level alone is not an entry signal. Direction, market structure, liquidity and lower-timeframe confirmation must also be evaluated.



\### 4.3 Zone models



Research two approaches to defining a level's interaction zone:



\*\*Model A — Fixed-dollar tolerance\*\*



A configurable distance above and below each level.



\*\*Model B — ATR-based tolerance\*\*



A configurable multiple of ATR(14), calculated using an explicitly specified timeframe.



The initial values, including any example such as ±$2 or 0.25 × ATR, are experimental candidates, not established settings.



Test parameter ranges and compare results. Avoid selecting parameters solely because they perform best on the same historical sample.



\### 4.4 Grid interaction classifications



Classify interactions into three distinct event types:



1\. \*\*Rejection:\*\* Price enters the zone but fails to establish acceptance beyond the level and subsequently moves away.

2\. \*\*Breakout:\*\* A completed candle closes beyond the relevant level.

3\. \*\*Breakout and retest:\*\* Price closes beyond a level, returns to test it, and subsequently resumes movement in the breakout direction.



Precise rules for acceptance, retest windows, zone entry and exit, and duplicate-event suppression remain to be defined before implementation.



\## 5. Market Structure



\### 5.1 Swing identification



Use confirmed swing highs and swing lows.



\- Swing high: a candle high exceeds the highs of the required neighbouring candles.

\- Swing low: a candle low is below the lows of the required neighbouring candles.



A swing becomes available to the strategy only after the required right-side candles have closed.



The swing confirmation window must be configurable and must not introduce look-ahead bias.



\### 5.2 Structure classification



\- Higher highs (HH) and higher lows (HL): bullish structure.

\- Lower highs (LH) and lower lows (LL): bearish structure.

\- Mixed structure: consolidation or unclear direction.



\### 5.3 Structural events



Track:



\- Break of Structure (BOS).

\- Change of Character (CHoCH).

\- Market Structure Shift (MSS).



BOS represents a break of a confirmed structural level in the direction of the established structure.



CHoCH represents a break against the previously established structural direction and may indicate a transition.



MSS is to be implemented and evaluated as a distinct entry-confirmation concept. Its exact operational definition must be formalised before coding; it must not simply be treated as another name for every CHoCH event.



\### 5.4 Timeframe responsibilities



\- D1: primary market structure and directional bias.

\- H4: confirmation or challenge of D1 structure.

\- H1: supporting structural context.

\- M15: local structure and setup analysis.

\- M5: entry-trigger analysis.



\### 5.5 M5 trigger experiments



Compare:



1\. BOS-only confirmation.

2\. MSS-only confirmation.

3\. BOS or MSS as alternative triggers.

4\. BOS/MSS with additional liquidity-sweep confirmation.



The research must establish whether these triggers improve entry quality and trade outcomes.



\## 6. Liquidity Analysis



\### 6.1 Liquidity reference points



Track:



\- Previous Day High (PDH).

\- Previous Day Low (PDL).

\- Previous Week High (PWH).

\- Previous Week Low (PWL).

\- Previous Month High (PMH).

\- Previous Month Low (PML).

\- Equal highs (EQH).

\- Equal lows (EQL).

\- Confirmed structural swing highs and lows.



\### 6.2 Sweep classification



\*\*Buy-side liquidity sweep (BSL):\*\*



Price trades above a previously identified high and closes back below that level.



This may indicate a bearish reversal opportunity.



\*\*Sell-side liquidity sweep (SSL):\*\*



Price trades below a previously identified low and closes back above that level.



This may indicate a bullish reversal opportunity.



A sweep is a potential market event, not an automatic entry signal.



\### 6.3 Liquidity research requirements



Record:



\- Liquidity level and source.

\- Sweep direction.

\- Penetration distance.

\- Time of sweep.

\- Closing price relative to the swept level.

\- Subsequent market structure.

\- Relevant grid level.

\- Trading session.

\- Subsequent price movement.



Equal-high/low tolerance, minimum sweep penetration, level expiry and relevance rules remain configurable research parameters.



\## 7. Trading Sessions and Time-of-Day Analysis



\### 7.1 Session priorities



Collect and classify data for all three sessions:



1\. London — high research priority.

2\. New York — high research priority.

3\. Asian — retain data and analyse its contribution.



Use named timezone references:



\- London: `Europe/London`

\- New York: `America/New\_York`

\- Asian reference: `Asia/Tokyo`



Session boundaries must be configurable. Daylight-saving transitions must be handled through timezone-aware conversion rather than fixed UTC offsets.



\### 7.2 Session research



Evaluate:



\- London and New York grid interactions.

\- Asian-session highs and lows.

\- London sweeps of Asian-session highs and lows.

\- New York sweeps of London-session highs and lows.

\- London/New York overlap.

\- Session-opening volatility.

\- Session-specific rejection and breakout behaviour.

\- Session-specific BOS, MSS and liquidity-sweep outcomes.



\### 7.3 Grid-visit time analysis



For every relevant grid level, record:



\- First approach time.

\- First touch time.

\- Number of visits.

\- Time spent inside the zone.

\- Time between visits.

\- Session of each visit.

\- Day of week.

\- Calendar date and month.

\- Relevant daily, weekly and monthly opens.

\- Subsequent price movement.



Compare outcomes by session, time of day and day of week.



Also investigate holidays, broker breaks, month-end and year-end behaviour.



\### 7.4 Forward evaluation horizons



Measure price behaviour after relevant events over candidate horizons:



\- 15 minutes.

\- 30 minutes.

\- 60 minutes.

\- 240 minutes.



These are research measurement horizons, not predetermined holding periods.



\## 8. Setup and Entry Framework



\### 8.1 General sequence



The proposed baseline sequence is:



1\. Establish D1 directional bias.

2\. Evaluate H4 confirmation or conflict.

3\. Identify relevant grid levels and zones.

4\. Evaluate liquidity around the relevant area.

5\. Identify an M15 setup.

6\. Wait for an M5 BOS or MSS trigger in the intended direction.

7\. Simulate entry only after the trigger is confirmed.



\### 8.2 Entry simulation



The proposed baseline is to simulate entry at the next M5 candle open after a valid, closed-candle confirmation.



This is a research assumption to validate. The simulator must account for executable bid/ask prices, spread and slippage rather than assuming every trade fills at an ideal chart price.



\### 8.3 Setup classification



Keep rejection, breakout and breakout/retest setups separately identifiable.



Record the exact conditions that qualified each setup so that results can be attributed to individual components.



\## 9. Stop-Loss Research



Compare three stop-loss models.



\### 9.1 Structural stop



Place the stop beyond a relevant confirmed swing or liquidity-sweep extreme.



\### 9.2 ATR stop



Calculate stop distance using ATR multiplied by a configurable factor.



The ATR timeframe, period and multiplier must be configurable.



\### 9.3 Grid-based stop



Place the stop beyond a relevant grid level according to the setup direction and structure.



The precise grid level and safety buffer must be defined and tested.



\### 9.4 Stop-loss evaluation



Compare the three models using identical entry signals where possible.



Record:



\- Stop distance.

\- Initial monetary risk.

\- Stop-out frequency.

\- Maximum adverse excursion.

\- Maximum favourable excursion.

\- Net result after costs.

\- Performance by session and setup type.



\## 10. Take-Profit Research



\### 10.1 Primary methodology



Use grid-to-grid targets.



Evaluate three target spacings independently:



\- Fine: $31.25.

\- Intermediate: $62.50.

\- Major: $125.00.



Select the next eligible grid level in the trade direction, rather than simply adding a distance to the entry price.



For example, from a bullish reference at $4,000.00, relevant higher levels include $4,031.25, $4,062.50 and $4,125.00.



For bearish trades, apply the equivalent logic in the opposite direction.



\### 10.2 Target evaluation



For each valid setup, evaluate all three target distances.



Record:



\- Target level.

\- Whether the target was reached.

\- Time to target.

\- Maximum favourable excursion.

\- Whether intermediate grid levels were reached first.

\- Whether the stop was reached first.

\- Net result after trading costs.



Fixed risk/reward targets and opposing liquidity targets may be investigated later as alternative models, but they are not the primary take-profit methodology in this initial specification.



\## 11. Position Sizing and Risk Controls



\### 11.1 Dynamic risk sizing



Use percentage-based risk rather than fixed lot sizes.



Initial research scenarios:



\- 0.25% of equity.

\- 0.50% of equity.

\- 1.00% of equity.



These are experimental scenarios, not recommendations.



Risk amount:



`Risk amount = Current equity × Risk percentage`



Position size must be derived from:



\- Entry price.

\- Stop-loss price.

\- Contract specification.

\- Tick size and tick value.

\- Account currency.

\- Volume minimum.

\- Volume maximum.

\- Volume step.

\- Applicable trading costs.



Broker specifications must be reverified before being used in the simulator. Historical observations must not be treated as permanent specifications.



\### 11.2 Risk constraints



\- Recalculate position size using current simulated equity.

\- Apply compounding through equity changes.

\- Never increase size beyond the configured risk budget.

\- If the broker's minimum volume would exceed the risk budget, skip the trade.

\- Enforce broker volume limits and increments.

\- Include spread, slippage and commissions where applicable.



\### 11.3 Open-position policy



Allow a maximum of one open position at a time.



\- Do not pyramid.

\- Do not add exposure to an existing position.

\- Record additional signals while a position is open, but do not execute them.

\- Re-evaluate new signals after the existing position closes.

\- Update equity before calculating the next position size.



\## 12. Backtesting Requirements



\### 12.1 Simulation principles



The backtester must:



\- Use historical data only.

\- Process events chronologically.

\- Avoid look-ahead bias.

\- Use closed candles for confirmed signals.

\- Align multi-timeframe data without exposing future bars.

\- Model one open position maximum.

\- Apply dynamic position sizing.

\- Account for spread, slippage and commissions.

\- Track equity and drawdown.

\- Record skipped trades and the reason for each skip.



\### 12.2 Intrabar ambiguity



If a candle reaches both stop-loss and take-profit levels and lower-timeframe or tick data cannot establish which occurred first, use a conservative execution assumption.



Document every execution assumption.



\### 12.3 Performance measurements



At minimum, calculate:



\- Total trades.

\- Winning and losing trades.

\- Win rate.

\- Gross profit and gross loss.

\- Net profit or loss.

\- Profit factor.

\- Average win and average loss.

\- Expectancy.

\- Maximum drawdown.

\- Average holding time.

\- Results by session.

\- Results by setup type.

\- Results by stop-loss model.

\- Results by take-profit spacing.

\- Results by risk scenario.



Do not judge a strategy by win rate alone.



\### 12.4 Research discipline



Separate development, validation and out-of-sample periods.



Avoid repeated tuning against the same test sample.



Retain baseline results and experiment logs so that changes can be compared objectively.



\## 13. Proposed Software Architecture



The following is an initial architectural proposal, subject to inspection of the existing repository before implementation:



```text

src/xauusd/

&#x20;   data/

&#x20;   bias/

&#x20;   market\_structure/

&#x20;       swings.py

&#x20;       bos\_choch.py

&#x20;       liquidity.py

&#x20;   levels/

&#x20;       price\_grid.py

&#x20;       open\_levels.py

&#x20;       zone\_models.py

&#x20;   time\_analysis/

&#x20;       sessions.py

&#x20;       level\_visits.py

&#x20;       time\_statistics.py

&#x20;   signals/

&#x20;   backtesting/

```



Strategy parameters should be maintained separately from historical data collection settings, initially in:



```text

config/strategy.yaml

```



Existing data collection and validation components should remain separate from strategy logic.



No implementation should begin until the specification and unresolved definitions have been reviewed.



\## 14. Unresolved Decisions and Parameters



The following items require explicit definitions or controlled experiments before they become fixed rules:



1\. Swing confirmation window for each timeframe.

2\. Exact operational definition of MSS.

3\. Exact BOS and CHoCH confirmation rules.

4\. Fixed-dollar zone tolerance range.

5\. ATR zone multiplier range and ATR timeframe.

6\. Grid-zone entry, exit and acceptance rules.

7\. Breakout/retest time limit.

8\. Duplicate grid-event suppression.

9\. EQH/EQL tolerance.

10\. Minimum liquidity-sweep penetration.

11\. Liquidity-level expiry and relevance rules.

12\. London, New York and Asian session boundaries.

13\. Structural stop buffer.

14\. ATR stop timeframe, period and multiplier.

15\. Grid-stop placement and buffer.

16\. Exact executable entry-price convention.

17\. Spread, slippage and commission assumptions.

18\. Historical broker contract specifications.

19\. Handling of partial fills, gaps and ambiguous intrabar execution.

20\. Development, validation and out-of-sample date ranges.



These decisions must be documented before the corresponding features are implemented.



\## 15. Research Completion Criteria



The strategy research phase should not be considered complete until:



\- Data integrity and timeframe alignment are validated.

\- Strategy rules are unambiguous and reproducible.

\- Every signal can be traced to its underlying conditions.

\- Backtests are free from known look-ahead bias.

\- Execution assumptions are documented.

\- Stop-loss and target models are compared.

\- Session-specific results are available.

\- Risk and drawdown metrics are reported.

\- Out-of-sample results are produced.

\- The final research report documents limitations and failed experiments as well as successful ones.



\---



\*\*Specification principle:\*\* Implement only rules that have been explicitly defined. Keep uncertain parameters configurable, test them systematically, and never present an unvalidated research result as established trading performance.

