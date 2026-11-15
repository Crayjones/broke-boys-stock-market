"""Translate the real backend's getters into the frontend's read-only views.

All writes go through the existing Broker. Views retain their source object so
cash, holdings and quotes stay current after transactions or market updates.
Every write is followed by an auto-save (user story 15).
"""

from dataclasses import dataclass
from datetime import datetime

from backend.broker import Broker
from backend.data_manager import DataManager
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
    def notes(self):
        return self._portfolio.get_notes()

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

    def get_price_history(self, ticker, days):
        """(dates, closes) for the last `days` days (user story 17). A market
        without get_price_history only has its recent closes, with no dates."""
        if hasattr(self._market, "get_price_history"):
            return self._market.get_price_history(ticker, days)
        stock = self.get_stock(ticker)
        closes = stock.history if stock is not None else []
        return [None] * len(closes), closes


class MasterPortfolioAdapter:
    def __init__(self, master):
        self._master = master

    def get_portfolios(self):
        return [PortfolioView(portfolio) for portfolio in self._master.get_portfolios()]

    def find_portfolio(self, portfolio_id):
        portfolio = self._master.find_portfolio(portfolio_id.strip().upper())
        return PortfolioView(portfolio) if portfolio is not None else None


class BrokerAdapter:
    def __init__(self, broker, market, master, data_manager=None):
        self._broker = broker
        self.market = MarketAdapter(market)
        self.master_portfolio = MasterPortfolioAdapter(master)
        self.saves = data_manager if data_manager is not None else DataManager()
        self.last_autosave = None   # when the game was last auto-saved this session
        self.autosave_error = None  # why the last auto-save failed, if it did
        self.loaded_from = None     # name of the save the current game was loaded from
        self.last_load = None       # LoadReport from that load (values at save time)

    def get_clients(self):
        return [ClientView(client) for client in self._broker.get_clients()]

    def find_client(self, client_id):
        client = self._broker.find_client(client_id.strip().upper())
        return ClientView(client) if client is not None else None

    def create_client(self, name, email):
        client = ClientView(self._broker.create_client(name, email))
        self.autosave()
        return client

    def create_portfolio(self, client_id):
        portfolio = PortfolioView(self._broker.create_portfolio(client_id.strip().upper()))
        self.autosave()
        return portfolio

    def delete_client(self, client_id):
        """Deletes the client and all of their portfolios."""
        self._broker.delete_client(client_id.strip().upper())
        self.autosave()

    def delete_portfolio(self, portfolio_id):
        self._broker.delete_portfolio(portfolio_id.strip().upper())
        self.autosave()

    def _transaction(self, transaction):
        """Every cash movement and trade ends here, so this is where it auto-saves."""
        self.autosave()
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

    # --- portfolio health (user story 14) -----------------------------------------
    def get_portfolio_health(self, portfolio_id):
        return self._broker.get_portfolio_health(portfolio_id)

    # --- dividends (user story 18) ------------------------------------------------
    def pay_dividend(self, ticker, amount_per_share):
        transactions = self._broker.pay_dividend(ticker, amount_per_share)
        self.autosave()
        return transactions

    def holders_of(self, ticker):
        """(number of portfolios, total shares) that own a stock."""
        portfolios = 0
        shares = 0
        for portfolio in self.master_portfolio.get_portfolios():
            owned = portfolio.holdings.get(ticker, 0)
            if owned > 0:
                portfolios += 1
                shares += owned
        return portfolios, shares

    # --- notes (user story 22) ----------------------------------------------------
    def add_note(self, portfolio_id, text):
        """Notes get the date and time so deadlines and strategies are easy to follow."""
        if not text or not text.strip():
            raise ValueError("Note cannot be empty.")
        note = datetime.now().strftime("%m/%d/%y %H:%M") + "  " + text.strip()
        self._broker.add_note(portfolio_id, note)
        self.autosave()

    def remove_note(self, portfolio_id, index):
        self._broker.remove_note(portfolio_id, index)
        self.autosave()

    # --- watchlist ----------------------------------------------------------------
    def get_watchlist(self):
        """The watched stocks, in the order they were added."""
        stocks = []
        for ticker in self._broker.get_watchlist():
            stock = self.market.get_stock(ticker)
            if stock is not None:
                stocks.append(stock)
        return stocks

    def add_to_watchlist(self, ticker):
        self._broker.add_to_watchlist(ticker)
        self.autosave()

    def remove_from_watchlist(self, ticker):
        self._broker.remove_from_watchlist(ticker)
        self.autosave()

    # --- saved games ------------------------------------------------------------
    def autosave(self):
        """Save to the AUTOSAVE slot. A failure never interrupts play; it is
        remembered in autosave_error and shown on the main menu and WRKSAV."""
        try:
            self.saves.autosave(self._broker)
        except Exception as exc:
            self.autosave_error = str(exc) or type(exc).__name__
            return False
        self.last_autosave = datetime.now()
        self.autosave_error = None
        return True

    def list_saves(self):
        return self.saves.list_saves()

    def save_game(self, name, description="", overwrite=False):
        return self.saves.save(self._broker, name, description, overwrite=overwrite)

    def delete_save(self, name):
        self.saves.delete(name)

    def load_game(self, name):
        """Replace the current game with a saved one; revalue it once prices are in."""
        report = self.saves.load(self._broker, name)
        self._loaded(report)
        return report

    def load_latest_game(self):
        """Auto-load (user story 16): returns (LoadReport or None, [problems])."""
        report, problems = self.saves.load_latest(self._broker)
        if report is not None:
            self._loaded(report)
        return report, problems

    def _loaded(self, report):
        self.loaded_from = report.get_name()
        self.last_load = report

    def revalue_portfolios(self):
        """Bring every portfolio's net balance up to the latest market prices."""
        return self._broker.revalue_portfolios()


def build_broker(market=None, data_manager=None):
    """Build the real broker; an existing market (and save folder, via a
    DataManager) can be supplied for offline tests."""
    if market is None:
        # Import lazily so offline tests can supply their own market without API access.
        from backend.Stock_Market import Stock_Market

        market = Stock_Market()
    master = MasterPortfolio()
    return BrokerAdapter(Broker(market=market, master_portfolio=master), market, master,
                         data_manager)