# 01 - LONG ONLY, ONE INDEX
# Buy an S&P 500 ETF once and hold it. This is the benchmark for every other lesson.
# Data: US Equities, daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *


class LongOnlyOneIndex(QCAlgorithm):

    def initialize(self):
        # 1. When and with how much money
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)

        # 2. What to trade. Prices are adjusted for splits and dividends by default.
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol

        # 3. What to compare against
        self.set_benchmark(self.spy)

    def on_data(self, data: Slice):
        # Runs once per day, when the daily bar arrives at the close.
        # If we own nothing, put 100% of the portfolio in SPY.
        if not self.portfolio.invested:
            self.set_holdings(self.spy, 1.0)
