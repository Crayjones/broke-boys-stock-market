"""Translate the real backend's getters into the frontend's read-only views.

All writes go through the existing Broker. Views retain their source object so
cash, holdings and quotes stay current after transactions or market updates.
"""

from dataclasses import dataclass
from datetime import datetime

from backend.broker import Broker
from backend.master_portfolio import MasterPortfolio


class ClientView:
    def __init__(self, client):
        self._client = client

    @property
    def client_id(self):
        return self._client.get_client_id()

    @property
    def name(self):
        return self._client.get_name()

    @property
    def email(self):
        return self._client.get_email()

    @property
    def created(self):
        return self._client.get_account_created().date()


class PortfolioView:
    def __init__(self, portfolio):
        self._portfolio = portfolio

    @property
    def portfolio_id(self):
        return self._portfolio.get_portfolio_id()

    @property
    def client_id(self):
        return self._portfolio.get_client_id()

    @property
    def cash(self):
        return self._portfolio.get_cash_balance()

    @property
    def holdings(self):
        return self._portfolio.get_holdings()


class StockView:
    def __init__(self, stock):
        self._stock = stock

    @property
    def ticker(self):
        return self._stock.get_ticker()

    @property
    def name(self):
        return self._stock.get_company_Name() or self.ticker

    @property
    def price(self):
        return self._stock.get_latest_Price()

    @property
    def bid(self):
        return self._stock.get_bid_Price()

    @property
    def ask(self):
        return self._stock.get_ask_Price()

    @property
    def day_low(self):
        return self._stock.get_day_Low()

    @property
    def day_high(self):
        return self._stock.get_day_High()

    @property
    def history(self):
        return list(self._stock.get_price_History())

    @property
    def prev_close(self):
        history = self.history
        return history[-2] if len(history) >= 2 else None

    @property
    def change(self):
        price, previous = self.price, self.prev_close
        return round(price - previous, 2) if price is not None and previous else None

    @property
    def change_pct(self):
        change, previous = self.change, self.prev_close
        return change / previous * 100 if change is not None and previous else None


@dataclass(frozen=True)
class TransactionView:
    txn_id: str
    timestamp: datetime
    type: str
    portfolio_id: str
    client_id: str
    ticker: str
    shares: int
    price: float
    amount: float

    @classmethod
    def from_backend(cls, transaction, client_id):
        return cls(
            transaction.get_transaction_id(), transaction.get_timestamp(),
            transaction.get_type(), transaction.get_portfolio_id(), client_id,
            transaction.get_ticker() or "", transaction.get_shares(),
            transaction.get_price(), transaction.get_total_amount(),
        )


class MarketAdapter:
    def __init__(self, market):
        self._market = market

    def get_all_stocks(self):
        return [StockView(stock) for stock in self._market.get_all_stocks()]

    def get_stock(self, ticker):
        try:
            stock = self._market.get_stock(ticker.strip().upper())
        except KeyError:
            return None
        return StockView(stock) if stock is not None else None

    def refresh_prices(self):
        return self._market.update_all_stocks()


class MasterPortfolioAdapter:
    def __init__(self, master):
        self._master = master

    def get_portfolios(self):
        return [PortfolioView(portfolio) for portfolio in self._master.get_portfolios()]

    def find_portfolio(self, portfolio_id):
        portfolio = self._master.find_portfolio(portfolio_id.strip().upper())
        return PortfolioView(portfolio) if portfolio is not None else None


class BrokerAdapter:
    def __init__(self, broker, market, master):
        self._broker = broker
        self.market = MarketAdapter(market)
        self.master_portfolio = MasterPortfolioAdapter(master)

    def get_clients(self):
        return [ClientView(client) for client in self._broker.get_clients()]

    def find_client(self, client_id):
        client = self._broker.find_client(client_id.strip().upper())
        return ClientView(client) if client is not None else None

    def create_client(self, name, email):
        return ClientView(self._broker.create_client(name, email))

    def create_portfolio(self, client_id):
        return PortfolioView(self._broker.create_portfolio(client_id.strip().upper()))

    def _transaction(self, transaction):
        portfolio = self.master_portfolio.find_portfolio(transaction.get_portfolio_id())
        return TransactionView.from_backend(transaction, portfolio.client_id)

    def deposit(self, portfolio_id, amount):
        return self._transaction(self._broker.deposit(portfolio_id.strip().upper(), amount))

    def withdraw(self, portfolio_id, amount):
        return self._transaction(self._broker.withdraw(portfolio_id.strip().upper(), amount))

    def buy(self, portfolio_id, ticker, shares):
        return self._transaction(self._broker.buy(
            portfolio_id.strip().upper(), ticker.strip().upper(), shares))

    def sell(self, portfolio_id, ticker, shares):
        return self._transaction(self._broker.sell(
            portfolio_id.strip().upper(), ticker.strip().upper(), shares))

    def get_transactions(self):
        # The real backend stores history on each portfolio, not on the broker.
        return sorted(
            [TransactionView.from_backend(transaction, portfolio.get_client_id())
             for portfolio in self._broker.get_portfolios()
             for transaction in portfolio.get_transactions()],
            key=lambda transaction: transaction.timestamp,
        )


def build_broker(market=None):
    """Build the real broker; an existing market can be supplied for offline tests."""
    if market is None:
        # Import lazily so offline tests can supply their own market without API access.
        from backend.Stock_Market import Stock_Market

        market = Stock_Market()
    master = MasterPortfolio()
    return BrokerAdapter(Broker(market=market, master_portfolio=master), market, master)
