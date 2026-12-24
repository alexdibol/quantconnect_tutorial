# QuantConnect Step by Step

**Alejandro Reynoso · December 2026**

[Read the tutorial (PDF)](https://drive.google.com/file/d/18A_WyFG3Vc1cp5p4Eoeoa2P5NqctEbh_/view) · [Browse the Python examples](code_files/) · [MIT licence](LICENSE)

What happens between a trading idea and a filled order? This companion to *QuantConnect Step by Step* follows that question through ten Python algorithms. Start with a single purchase of an S&P 500 ETF. By the final lesson, you will be managing long and short positions across six commodity futures markets.

The central skill is learning to explain a backtest. You should be able to trace a trade from the information available at the time, through the decision rule and the order, to its effect on portfolio risk and return.

## Part I — Foundations

Chapters A–E introduce the QuantConnect workspace, the LEAN engine and the Python needed to read an algorithm. You will create a project, run a backtest and learn how LEAN delivers market data, scheduled events and order updates to your code.

### Run your first backtest

1. Create a Python project in [QuantConnect](https://www.quantconnect.com/).
2. Open [Lesson 1](code_files/01_LONG_ONLY_ONE_INDEX/QUANTCONNECT/main.py) and copy the entire file into the project’s `main.py`, replacing the starter code.
3. Run the backtest. The example starts with $100,000 and uses SPY as both its investment and its benchmark.
4. Open the orders and compare the first fill with the first daily bar. When did the algorithm decide to buy? When did it actually acquire the shares?
5. Save the result for comparison. Use a separate project for each subsequent lesson.

Each file is a complete LEAN algorithm. All ten specify **1 January 2015 to 31 December 2025**. Lessons 1–9 use daily US equity or ETF data. Lesson 10 uses hourly and daily US futures data. Check your environment’s data access and Python packages before running the examples, particularly `hmmlearn` in Lesson 8 and `statsmodels` in Lesson 9.

### Six questions for reading any algorithm

| Question | Where to look |
| --- | --- |
| What is the trading idea? | Opening comments and class name |
| What can it trade? | Asset subscriptions in `initialize` |
| When does it make decisions? | `on_data` and `schedule.on` |
| What triggers a purchase, and how large is it? | Entry conditions, target weights and order quantities |
| What closes the position? | Exit rules, rebalancing and `liquidate` |
| What must be true before it can act? | Warm-up, data availability, indicator readiness and early returns |

## Part II — Ten working examples

Page numbers refer to the printed pages of the December 2026 tutorial. Each link opens the corresponding Python source.

| Lesson | Page | What the algorithm does | Code |
| --- | ---: | --- | --- |
| 01 · Long only, one index | 35 | Buy SPY once and hold it. Use this as the benchmark for later experiments. | [main.py](code_files/01_LONG_ONLY_ONE_INDEX/QUANTCONNECT/main.py) |
| 02 · Scheduled orders | 41 | Use the trading calendar to hold Apple around the turn of each month. | [main.py](code_files/02_SCHEDULED_ORDERS_ONE_STOCK/QUANTCONNECT/main.py) |
| 03 · Limit orders | 48 | Bid below the market for IBM, then use the actual fill price to set the exit order. | [main.py](code_files/03_LIMIT_ORDERS_ONE_STOCK/QUANTCONNECT/main.py) |
| 04 · Technical indicators for one stock | 56 | Compare Apple’s 50-day and 200-day averages and use the 14-day RSI to filter entries. | [main.py](code_files/04_TECHNICALS_ONE_STOCK/QUANTCONNECT/main.py) |
| 05 · Technical indicators for several stocks | 63 | Filter stocks by trend, rank them by six-month return and equally weight the top three. | [main.py](code_files/05_TECHNICALS_SEVERAL_STOCKS/QUANTCONNECT/main.py) |
| 06 · Capital asset pricing model | 71 | Estimate alpha and beta relative to SPY and select up to three stocks with positive estimated alpha. | [main.py](code_files/06_CAPITAL_ASSET_PRICING_MODEL/QUANTCONNECT/main.py) |
| 07 · Black–Litterman | 79 | Blend a reference portfolio with one view about the relative returns of the strongest and weakest ETFs. | [main.py](code_files/07_BLACK_LITTERMAN/QUANTCONNECT/main.py) |
| 08 · Hidden Markov model | 88 | Refit a two-state model weekly and switch between SPY and cash as the estimated volatility regime changes. | [main.py](code_files/08_HIDDEN_MARKOV_MODEL/QUANTCONNECT/main.py) |
| 09 · Pairs trading with cointegration | 95 | Test Australian and Canadian equity ETFs (EWA and EWC) for cointegration and trade deviations in their spread. | [main.py](code_files/09_PAIRS_TRADE_COINTEGRATION/QUANTCONNECT/main.py) |
| 10 · Commodity futures | 103 | Follow 12-month trends across six commodities, size positions by risk and roll expiring contracts. | [main.py](code_files/10_COMMODITY_FUTURES/QUANTCONNECT/main.py) |

## Part III — Is the strategy any good?

Chapter F (page 112) examines four ways a convincing backtest can mislead you.

- **Look-ahead bias.** In Lesson 8, check that every model fit uses only observations available on the decision date.
- **Survivorship bias.** Lessons 5 and 6 use a fixed list of companies selected with hindsight. Which firms would have qualified at the start of the test?
- **Overfitting.** If you try dozens of moving-average combinations in Lesson 4, record every trial and reserve an untouched period for evaluation.
- **Trading costs.** In Lesson 9, account for both legs of the trade. Test how spreads, slippage and borrowing costs affect the result.

**Classroom exercise.** Compare Lessons 1 and 8 over the same dates. Record annualised return, maximum drawdown, time invested and turnover. If the regime model reduced drawdown, compare it with a fixed allocation to SPY and cash at similar average exposure. How much of the improvement can you explain simply by holding less equity?

## Educational disclaimer

These examples are for educational and research purposes only. They do not constitute investment advice or a recommendation to trade. Backtests are hypothetical, depend on modelling assumptions and cannot guarantee future results. Trading involves risk of loss.

## Authorship and AI disclosure

Alejandro Reynoso designed this tutorial and its learning objectives. AI tools assisted with drafting, coding and editing. The author retains editorial control and takes full responsibility for the design, pedagogical intent, accuracy and final content of this repository, including the examples and documentation.

## Copyright and licence

Copyright © 2026 Alejandro Reynoso. The original code and documentation in this repository are released under the [MIT License](LICENSE). Third-party software and market data remain subject to their respective licences and terms of use.
