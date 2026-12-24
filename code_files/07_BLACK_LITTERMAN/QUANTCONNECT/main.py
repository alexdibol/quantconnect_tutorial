# 07 - BLACK-LITTERMAN
# Start from a reference portfolio, add one view ("the 12-month winner will beat
# the 12-month loser"), and hold the blended portfolio. Rebalance monthly.
# Data: US Equities (ETFs), daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *
import numpy as np


class BlackLittermanOneView(QCAlgorithm):

    # Reference ("equilibrium") weights. Illustrative round numbers: edit them.
    REFERENCE = {"SPY": 0.40, "EFA": 0.20, "EEM": 0.10, "IEF": 0.25, "GLD": 0.05}
    DELTA = 2.5    # risk aversion
    TAU = 0.05     # uncertainty about the equilibrium returns
    VIEW = 0.02    # winner beats loser by 2% a year

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.settings.seed_initial_prices = True   # have a price before the first event
        self.assets = [self.add_equity(t, Resolution.DAILY).symbol for t in self.REFERENCE]
        self.reference = np.array(list(self.REFERENCE.values()))

        self.schedule.on(self.date_rules.month_start(self.assets[0]),
                         self.time_rules.after_market_open(self.assets[0], 30),
                         self.rebalance)

    def rebalance(self):
        history = self.history(self.assets, 253, Resolution.DAILY)
        prices = history["close"].unstack(level=0)[self.assets].dropna()
        sigma = prices.pct_change().dropna().cov().values * 252    # annual covariance

        # 1. Equilibrium returns implied by the reference weights
        pi = self.DELTA * sigma @ self.reference

        # 2. The view: +1 on the 12-month winner, -1 on the loser
        momentum = (prices.iloc[-1] / prices.iloc[0] - 1).values
        p = np.zeros((1, len(self.assets)))
        p[0, momentum.argmax()] = 1
        p[0, momentum.argmin()] = -1
        q = np.array([self.VIEW])

        # 3. Blend equilibrium and view
        ts = self.TAU * sigma
        omega = p @ ts @ p.T                                       # view uncertainty
        posterior = pi + ts @ p.T @ np.linalg.inv(p @ ts @ p.T + omega) @ (q - p @ pi)

        # 4. Turn returns into weights: long only, adding up to 100%
        weights = np.linalg.solve(self.DELTA * sigma, posterior).clip(min=0)
        weights /= weights.sum()
        self.set_holdings([PortfolioTarget(s, w) for s, w in zip(self.assets, weights.tolist())])
