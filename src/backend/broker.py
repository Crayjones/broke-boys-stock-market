from .client import Client
from .portfolio import Portfolio

class Broker:
    def __init__(self, clients=None, market=None, master_portfolio=None):
        self._clients = clients.copy() if clients is not None else {}
        self._market = market
        self._master_portfolio = master_portfolio
        self._watchlist = []  # tickers the broker is keeping an eye on

# Client Logic
    def create_client(self, name, email):
        id = 1
        client_id = f"C{id:03d}"

        while client_id in self._clients:
            id += 1
            client_id = f"C{id:03d}"

        client = Client(client_id, name, email)
        self._clients[client_id] = client

        return client

    def get_clients(self):
        return list(self._clients.values())

    def delete_client(self, client_id):
        client = self.find_client(client_id)

        if client is None:
            raise ValueError("Client does not exist")

        for portfolio in client.get_portfolios():
            self.delete_portfolio(portfolio.get_portfolio_id())

        del self._clients[client_id]
        return client

    def find_client(self, client_id):
        return self._clients.get(client_id)

# Portfolio Logic
    def delete_portfolio(self, portfolio_id):
        portfolio = self.find_portfolio(portfolio_id)

        if portfolio is None:
            raise ValueError("Portfolio does not exist")

        client = self.find_client(portfolio.get_client_id())
        if client is not None:
            client.remove_portfolio(portfolio_id)

        self._master_portfolio.remove_portfolio(portfolio_id)
        return portfolio

    def create_portfolio(self, client_id, starting_cash=0.0):
        client = self.find_client(client_id)

        if client is None:
            raise ValueError("Client does not exist")

        if starting_cash < 0:
            raise ValueError("Starting cash cannot be negative")

        id = 1
        portfolio_id = f"P{id:03d}"

        while self._master_portfolio.find_portfolio(portfolio_id) is not None:
            id += 1
            portfolio_id = f"P{id:03d}"

        portfolio = Portfolio(portfolio_id, client_id, starting_cash)
        
        client.add_portfolio(portfolio)
        self._master_portfolio.add_portfolio(portfolio)

        return portfolio

    def get_portfolios(self):
        return self._master_portfolio.get_portfolios()

    def find_portfolio(self, portfolio_id):
        return self._master_portfolio.find_portfolio(portfolio_id)

    def get_market(self):
        return self._market

# Watchlist logic (user story 23)
    def add_to_watchlist(self, ticker):
        ticker = ticker.strip().upper()
        if not ticker:
            raise ValueError("Enter a ticker to add.")
        if self._market.stocks.get(ticker) is None:
            raise ValueError(f"{ticker} isn't a stock the market tracks.")
        if ticker in self._watchlist:
            raise ValueError(f"{ticker} is already on the watchlist.")
        self._watchlist.append(ticker)

    def remove_from_watchlist(self, ticker):
        ticker = ticker.strip().upper()
        if ticker not in self._watchlist:
            raise ValueError(f"{ticker} is not on the watchlist.")
        self._watchlist.remove(ticker)

    def get_watchlist(self):
        return list(self._watchlist)

# Dividend logic
    def pay_dividend(self, ticker, amount_per_share):
        ticker = ticker.strip().upper()
        if amount_per_share <= 0:
            raise ValueError("Dividend per share must be positive.")

        transactions = []
        for portfolio in self.get_portfolios():
            if portfolio.get_holdings().get(ticker, 0) > 0:
                transactions.append(portfolio.pay_dividend(ticker, amount_per_share))

        if not transactions:
            raise ValueError(f"No portfolio owns {ticker}, so there is no one to pay.")
        return transactions

# Health logic
    def get_portfolio_health(self, portfolio_id):
        portfolio = self.find_portfolio(portfolio_id)
        if portfolio is None:
            raise ValueError("Portfolio does not exist")
        if not portfolio.can_value(self._market):
            return None
        return portfolio.get_health(self._market)

# Notes logic
    def add_note(self, portfolio_id, note):
        portfolio = self.find_portfolio(portfolio_id)
        if portfolio is None:
            raise ValueError("Portfolio does not exist")
        portfolio.add_note(note)

    def remove_note(self, portfolio_id, index):
        portfolio = self.find_portfolio(portfolio_id)
        if portfolio is None:
            raise ValueError("Portfolio does not exist")
        portfolio.remove_note(index)

# Saved game logic
    def load_state(self, clients, portfolios, watchlist=()):
        clients_by_id = {client.get_client_id(): client for client in clients}
        seen = set()
        for portfolio in portfolios:
            if portfolio.get_client_id() not in clients_by_id:
                raise ValueError(f"Portfolio {portfolio.get_portfolio_id()} belongs to "
                                 f"unknown client {portfolio.get_client_id()}.")
            if portfolio.get_portfolio_id() in seen:
                raise ValueError(f"Portfolio {portfolio.get_portfolio_id()} appears twice.")
            seen.add(portfolio.get_portfolio_id())

        self._clients = clients_by_id
        self._watchlist = list(watchlist)
        self._master_portfolio.clear()
        for portfolio in portfolios:
            clients_by_id[portfolio.get_client_id()].add_portfolio(portfolio)
            self._master_portfolio.add_portfolio(portfolio)
            # A saved game may hold a stock the market isn't tracking yet.
            for ticker in portfolio.get_holdings():
                if ticker not in self._market.stocks:
                    self._market.add_stock(ticker)
        for ticker in self._watchlist:
            if ticker not in self._market.stocks:
                self._market.add_stock(ticker)

    def revalue_portfolios(self):
        values = {}
        for portfolio in self.get_portfolios():
            if portfolio.can_value(self._market):
                values[portfolio.get_portfolio_id()] = portfolio.update_net_balance(self._market)
            else:
                values[portfolio.get_portfolio_id()] = None
        return values
        
# Transaction Logic
    def deposit(self, portfolio_id, amount):
        portfolio = self.find_portfolio(portfolio_id)

        if portfolio is None:
            raise ValueError("Portfolio does not exist")

        if amount <= 0:
            raise ValueError("Amount must be positive")

        return portfolio.deposit(amount)

    def withdraw(self, portfolio_id, amount):
        portfolio = self.find_portfolio(portfolio_id)

        if portfolio is None:
            raise ValueError("Portfolio does not exist")

        if amount <= 0:
            raise ValueError("Amount must be positive")

        return portfolio.withdraw(amount)

    def buy(self, portfolio_id, ticker, shares):
        portfolio = self.find_portfolio(portfolio_id)

        if portfolio is None:
            raise ValueError("Portfolio does not exist")

        if not isinstance(shares, int) or shares <= 0:
            raise ValueError("Shares must be a positive integer")

        stock = self._market.stocks.get(ticker)

        if stock is None:
            raise ValueError("Stock does not exist")

        if stock.get_latest_Price() is None:
            raise ValueError("Price not available yet, try again shortly")

        return portfolio.buy(stock, shares)

    def sell(self, portfolio_id, ticker, shares):
        portfolio = self.find_portfolio(portfolio_id)

        if portfolio is None:
            raise ValueError("Portfolio does not exist")

        if not isinstance(shares, int) or shares <= 0:
            raise ValueError("Shares must be a positive integer")

        stock = self._market.stocks.get(ticker)

        if stock is None:
            raise ValueError("Stock does not exist")

        if stock.get_latest_Price() is None:
            raise ValueError("Price not available yet, try again shortly")

        return portfolio.sell(stock, shares)