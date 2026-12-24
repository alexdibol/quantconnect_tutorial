# 04 - TECHNICALS, ONE STOCK
# Own the stock while its 50-day average is above its 200-day average.
# Do not open a new position when the 14-day RSI says it is overbought.
# Data: US Equities, daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *


class TechnicalsOneStock(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.stock = self.add_equity("AAPL", Resolution.DAILY).symbol

        # Indicators created this way update themselves with every new bar
        self.fast = self.sma(self.stock, 50, Resolution.DAILY)
        self.slow = self.sma(self.stock, 200, Resolution.DAILY)
        self.strength = self.rsi(self.stock, 14, MovingAverageType.WILDERS, Resolution.DAILY)

        # Feed 200 days of history before the first trade so the averages are ready
        self.set_warm_up(200, Resolution.DAILY)

    def on_data(self, data: Slice):
        if self.is_warming_up or not self.slow.is_ready:
            return

        uptrend = self.fast.current.value > self.slow.current.value
        overbought = self.strength.current.value > 70
        invested = self.portfolio[self.stock].invested

        if uptrend and not overbought and not invested:
            self.set_holdings(self.stock, 1.0)
        elif not uptrend and invested:
            self.liquidate(self.stock)

        self.plot("Averages", "SMA 50", self.fast.current.value)
        self.plot("Averages", "SMA 200", self.slow.current.value)
