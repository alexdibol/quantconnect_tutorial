# 02 - SCHEDULED ORDERS, ONE STOCK
# Hold one stock only around the turn of the month (last trading day + first three).
# Data: US Equities, daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *


class ScheduledTurnOfMonth(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.stock = self.add_equity("AAPL", Resolution.DAILY).symbol

        # ENTRY: one trading day before the last one, 30 minutes before the close
        self.schedule.on(self.date_rules.month_end(self.stock, 1),
                         self.time_rules.before_market_close(self.stock, 30),
                         self.enter)

        # EXIT: third trading day of the new month (offset 0 = first), same time
        self.schedule.on(self.date_rules.month_start(self.stock, 2),
                         self.time_rules.before_market_close(self.stock, 30),
                         self.exit)

    def enter(self):
        # 95% leaves a cushion: we size on the last known price, but fill at the close
        quantity = self.calculate_order_quantity(self.stock, 0.95)
        if quantity > 0:
            self.market_on_close_order(self.stock, quantity)

    def exit(self):
        quantity = self.portfolio[self.stock].quantity
        if quantity > 0:
            self.market_on_close_order(self.stock, -quantity)
