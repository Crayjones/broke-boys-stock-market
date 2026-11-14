from .client import Client
from .portfolio import Portfolio
from .Stock_Market import Stock_Market

class Broker:
    def __init__(self, clients=None, market=None, master_portfolio=None):
        self._clients = clients.copy() if clients is not None else {}
        self._market = market
        self._master_portfolio = master_portfolio
        self.Watchlist = []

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

    def find_client(self, client_id):
        return self._clients.get(client_id)

# Portfolio Logic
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

# Watchlist
def addStock(self):
    stock_to_add = input("What stock would you like to put on the watchlist (by ticker)\t")

    
    check = Stock_Market.get_stock(self, stock_to_add.upper())

    if (check == None):
        print("That ticker doesn't exist.")
        return
    else: 
        self.Watchlist.append(stock_to_add.upper())

def removeStock(self):
    stock_to_remove = input("What stock would you like to remove (by ticker)?\t")

    if stock_to_remove in self.Watchlist:
        self.Watchlist.remove(stock_to_remove)
    else:
        print("That ticker is not on the watchlist!")
        return

def printWatchlist(self):
    i=0
    for item in self.Watchlist:
        i+=1
        print(f"{i}: \n")
        Stock_Market.get_stock(self,self.Watchlist[item])