<<<<<<< Updated upstream
=======
from .transaction import Transaction

>>>>>>> Stashed changes
class MasterPortfolio:

    def __init__(self):
        self._portfolios = []

    def add_portfolio(self, portfolio):
        if self.find_portfolio(portfolio.get_portfolio_id()) is not None:
            raise ValueError("That portfolio is already in the master portfolio.")
        self._portfolios.append(portfolio)

    def get_portfolios(self):
        return self._portfolios

    def find_portfolio(self, portfolio_id):
        for portfolio in self._portfolios:
            if portfolio.get_portfolio_id() == portfolio_id:
                return portfolio
        return None

    def get_total_cash(self):
        return round(sum(p.get_cash_balance() for p in self._portfolios), 2)

    def get_combined_holdings(self):
        combined = {}
        for portfolio in self._portfolios:
            for ticker, shares in portfolio.get_holdings().items():
                combined[ticker] = combined.get(ticker, 0) + shares
        return combined

    def get_total_value(self, market):
        return round(sum(p.update_net_balance(market) for p in self._portfolios), 2)

    def get_all_transactions(self):
        all_transactions = []
        for portfolio in self._portfolios:
            all_transactions.extend(portfolio.get_transactions())
        all_transactions.sort(key=lambda t: t.get_timestamp())
        return all_transactions

    def __len__(self):
        return len(self._portfolios)