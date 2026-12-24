# 03 - LIMIT ORDERS, ONE STOCK
# Bid below the market, then offer above the fill. Give up after ten trading days.
# Data: US Equities, daily bars (free in QuantConnect Cloud).
from AlgorithmImports import *


class LimitOrdersOneStock(QCAlgorithm):

    DISCOUNT = 0.02   # buy limit: 2% below the last close
    TARGET = 0.02     # sell limit: 2% above the fill price
    MAX_DAYS = 10     # time stop, in trading days

    def initialize(self):
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2025, 12, 31)
        self.set_cash(100_000)
        self.stock = self.add_equity("IBM", Resolution.DAILY).symbol
        self.days_held = 0

    def on_data(self, data: Slice):
        if not data.bars.contains_key(self.stock):
            return
        close = data.bars[self.stock].close

        if self.portfolio[self.stock].invested:
            # We own it and the sell limit is working. Check the time stop.
            self.days_held += 1
            if self.days_held >= self.MAX_DAYS:
                self.transactions.cancel_open_orders(self.stock)
                self.liquidate(self.stock)
        else:
            # Flat: replace yesterday's unfilled bid with a fresh one
            self.transactions.cancel_open_orders(self.stock)
            limit_price = round(close * (1 - self.DISCOUNT), 2)
            quantity = int(0.95 * self.portfolio.total_portfolio_value / limit_price)
            self.limit_order(self.stock, quantity, limit_price)

    def on_order_event(self, order_event: OrderEvent):
        # When the BUY fills, immediately place the profit-taking SELL limit
        if order_event.status == OrderStatus.FILLED and order_event.fill_quantity > 0:
            self.days_held = 0
            target = round(order_event.fill_price * (1 + self.TARGET), 2)
            self.limit_order(self.stock, -order_event.fill_quantity, target)
