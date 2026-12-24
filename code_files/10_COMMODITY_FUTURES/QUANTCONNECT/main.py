# 10 - COMMODITY FUTURES TREND FOLLOWING
# Each month: go long the commodities that rose over 12 months and short those
# that fell, with equal risk in each. Roll to the next contract automatically.
# Data: US Futures, hourly and daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *
import numpy as np


class CommodityTrend(QCAlgorithm):

    RISK_PER_MARKET = 0.05   # annual volatility budget for each market

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(1_000_000)   # full-size contracts are large
        self.settings.seed_initial_prices = True   # have a price before the first event

        tickers = [Futures.Energies.CRUDE_OIL_WTI, Futures.Energies.NATURAL_GAS,
                   Futures.Metals.GOLD, Futures.Metals.COPPER,
                   Futures.Grains.CORN, Futures.Grains.SOYBEANS]
        # A continuous future joins successive contracts into one price series
        self.futures = [self.add_future(t, Resolution.HOUR,
                                        data_mapping_mode=DataMappingMode.OPEN_INTEREST,
                                        data_normalization_mode=DataNormalizationMode.BACKWARDS_RATIO,
                                        contract_depth_offset=0) for t in tickers]
        self.target = {f.symbol: 0 for f in self.futures}      # contracts we want
        self.contract = {}                                      # contract we last traded

        first = self.futures[0].symbol
        self.schedule.on(self.date_rules.month_start(first), self.time_rules.at(10, 45), self.signal)
        self.schedule.on(self.date_rules.every_day(first), self.time_rules.at(11, 0), self.trade)

    def signal(self):
        for future in self.futures:
            if future.mapped is None or not self.securities[future.mapped].has_data:
                continue
            history = self.history(future.symbol, 253, Resolution.DAILY)
            if len(history) < 200:
                continue
            closes = history["close"]
            direction = np.sign(closes.iloc[-1] / closes.iloc[0] - 1)
            volatility = closes.pct_change().iloc[-60:].std() * np.sqrt(252)

            # Contracts = money at risk / risk of one contract
            price = self.securities[future.mapped].price
            one_contract = price * future.symbol_properties.contract_multiplier * volatility
            budget = self.RISK_PER_MARKET * self.portfolio.total_portfolio_value
            self.target[future.symbol] = int(direction * round(budget / one_contract))

    def trade(self):
        # Every day: leave the old contract if the series has rolled, then match the target
        for future in self.futures:
            old, new = self.contract.get(future.symbol), future.mapped
            if new is None or not self.securities[new].has_data:
                continue
            if old is not None and old != new and self.portfolio[old].invested:
                self.liquidate(old, tag="Roll")
            difference = self.target[future.symbol] - self.portfolio[new].quantity
            if difference != 0:
                self.market_order(new, difference)
            self.contract[future.symbol] = new
