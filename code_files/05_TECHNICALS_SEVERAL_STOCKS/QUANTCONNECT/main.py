# 05 - TECHNICALS, SEVERAL STOCKS
# Each month: keep stocks above their 200-day average, rank them by six-month
# return, and hold the best three in equal weights.
# Data: US Equities, daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *


class TechnicalsSeveralStocks(QCAlgorithm):

    TICKERS = ["AAPL", "BAC", "XOM", "JNJ", "WMT", "PG", "CAT", "WM", "VZ", "NEE"]
    HOLD = 3

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)

        # One small dictionary per indicator, keyed by symbol
        self.average, self.momentum = {}, {}
        for ticker in self.TICKERS:
            symbol = self.add_equity(ticker, Resolution.DAILY).symbol
            self.average[symbol] = self.sma(symbol, 200, Resolution.DAILY)
            self.momentum[symbol] = self.roc(symbol, 126, Resolution.DAILY)

        self.set_warm_up(200, Resolution.DAILY)
        self.schedule.on(self.date_rules.month_start(symbol),
                         self.time_rules.after_market_open(symbol, 30),
                         self.rebalance)

    def rebalance(self):
        if self.is_warming_up:
            return

        # Step 1 - filter: price above its 200-day average
        passed = [s for s, avg in self.average.items()
                  if avg.is_ready and self.securities[s].price > avg.current.value]

        # Step 2 - rank: strongest six-month return first
        passed.sort(key=lambda s: self.momentum[s].current.value, reverse=True)

        # Step 3 - hold the best three; an empty slot stays in cash
        targets = [PortfolioTarget(s, 1 / self.HOLD) for s in passed[:self.HOLD]]
        if targets:
            self.set_holdings(targets, liquidate_existing_holdings=True)
        else:
            self.liquidate()
