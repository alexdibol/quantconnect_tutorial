# 09 - LONG/SHORT PAIRS TRADE WITH COINTEGRATION
# Test each month whether two country ETFs are cointegrated. If so, sell the
# spread when it is unusually wide, buy it when unusually narrow, and close at normal.
# Data: US Equities (ETFs), daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *
import numpy as np
from statsmodels.tsa.stattools import coint


class PairsCointegration(QCAlgorithm):

    LOOKBACK = 252       # formation window, trading days
    MAX_P_VALUE = 0.10   # cointegration test threshold
    ENTRY, EXIT, STOP = 2.0, 0.5, 4.0   # z-score levels

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.ewa = self.add_equity("EWA", Resolution.DAILY).symbol   # Australia
        self.ewc = self.add_equity("EWC", Resolution.DAILY).symbol   # Canada
        self.tradable = False

        self.schedule.on(self.date_rules.month_start(self.ewa),
                         self.time_rules.after_market_open(self.ewa, 30),
                         self.estimate)

    def estimate(self):
        # Never change the ruler while a trade is open
        if self.portfolio.invested:
            return
        history = self.history([self.ewa, self.ewc], self.LOOKBACK, Resolution.DAILY)
        logs = np.log(history["close"].unstack(level=0).dropna())
        a, b = logs[self.ewa].values, logs[self.ewc].values

        # Hedge ratio by regression: log(EWA) = hedge * log(EWC) + intercept + spread
        self.hedge, self.intercept = np.polyfit(b, a, 1)
        self.deviation = (a - self.hedge * b - self.intercept).std()
        p_value = coint(a, b)[1]
        self.tradable = p_value < self.MAX_P_VALUE and self.hedge > 0
        self.log(f"hedge ratio={self.hedge:.2f} p-value={p_value:.3f} tradable={self.tradable}")

    def on_data(self, data: Slice):
        if not (data.bars.contains_key(self.ewa) and data.bars.contains_key(self.ewc)):
            return
        if not self.tradable and not self.portfolio.invested:
            return

        # How many standard deviations is the spread away from normal?
        spread = (np.log(data.bars[self.ewa].close)
                  - self.hedge * np.log(data.bars[self.ewc].close) - self.intercept)
        z = spread / self.deviation

        if self.portfolio.invested:
            if abs(z) > self.STOP:
                self.tradable = False        # broken pair: wait for the next test
                self.liquidate()
            elif abs(z) < self.EXIT:
                self.liquidate()
        elif self.ENTRY < abs(z) < self.STOP:
            # z high: EWA is expensive, so short EWA and buy EWC. z low: the opposite.
            side = -1 if z > 0 else 1
            gross = 1 + self.hedge
            self.set_holdings([PortfolioTarget(self.ewa, float(side / gross)),
                               PortfolioTarget(self.ewc, float(-side * self.hedge / gross))])
