# 06 - CAPITAL ASSET PRICING MODEL
# Each month: regress each stock on the market, read alpha and beta, and hold
# the three stocks with the largest positive alpha.
# Data: US Equities, daily bars, and the built-in risk-free rate (both free).
from AlgorithmImports import *
import numpy as np


class CapmAlphaRanking(QCAlgorithm):

    TICKERS = ["AAPL", "BAC", "XOM", "JNJ", "WMT", "PG", "CAT", "WM", "VZ", "NEE"]
    HOLD = 3
    LOOKBACK = 252   # one year of daily returns

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.settings.seed_initial_prices = True   # have a price before the first event
        self.market = self.add_equity("SPY", Resolution.DAILY).symbol
        self.stocks = [self.add_equity(t, Resolution.DAILY).symbol for t in self.TICKERS]

        self.schedule.on(self.date_rules.month_start(self.market),
                         self.time_rules.after_market_open(self.market, 30),
                         self.rebalance)

    def rebalance(self):
        # Daily returns: one column per symbol
        history = self.history(self.stocks + [self.market], self.LOOKBACK + 1, Resolution.DAILY)
        returns = history["close"].unstack(level=0).pct_change().dropna()

        # Excess returns: subtract the daily risk-free rate
        risk_free = self.risk_free_interest_rate_model.get_interest_rate(self.time) / 252
        excess = returns - risk_free
        market = excess[self.market]

        # CAPM regression: stock = alpha + beta * market + noise
        alphas = {}
        for stock in self.stocks:
            beta, alpha = np.polyfit(market, excess[stock], 1)
            alphas[stock] = alpha * 252      # annualised
            self.log(f"{stock.value}: beta={beta:.2f} alpha={alpha * 252:.1%}")

        # Hold the largest positive alphas in equal weights
        ranked = sorted(alphas, key=alphas.get, reverse=True)
        best = [s for s in ranked if alphas[s] > 0][:self.HOLD]
        targets = [PortfolioTarget(s, 1 / self.HOLD) for s in best]
        if targets:
            self.set_holdings(targets, liquidate_existing_holdings=True)
        else:
            self.liquidate()
