# 08 - HIDDEN MARKOV MODEL
# Each week: fit a two-state model to SPY returns. Own SPY in the calm state,
# hold cash in the turbulent state.
# Data: US Equities, daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *
from hmmlearn.hmm import GaussianHMM


class HiddenMarkovRegimes(QCAlgorithm):

    LOOKBACK = 1000   # about four years of daily returns

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.settings.seed_initial_prices = True   # have a price before the first event
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol

        self.schedule.on(self.date_rules.week_start(self.spy),
                         self.time_rules.after_market_open(self.spy, 30),
                         self.rebalance)

    def rebalance(self):
        closes = self.history(self.spy, self.LOOKBACK, Resolution.DAILY)["close"]
        returns = closes.pct_change().dropna().values.reshape(-1, 1) * 100   # in percent

        # Fit two hidden states, each with its own mean and variance
        model = GaussianHMM(n_components=2, covariance_type="diag",
                            n_iter=200, random_state=42)
        model.fit(returns)

        # State numbers are arbitrary: identify "calm" as the one with less variance
        calm = model.covars_.flatten().argmin()
        probability_calm = float(model.predict_proba(returns)[-1, calm])
        self.plot("Regime", "P(calm)", probability_calm)

        if probability_calm > 0.5:
            if not self.portfolio.invested:
                self.set_holdings(self.spy, 1.0)
        else:
            self.liquidate()
