from .transaction import Transaction
from .transaction_log import TransactionLog

class Portfolio:
    def __init__(self, portfolio_id, client_id, starting_cash=0.0):
        self._portfolio_id = portfolio_id
        self._client_id = client_id
        self._cash_balance = 0.0
        self._net_balance = 0.0
        self._holdings = {}
        self._average_prices = {}
        self._notes = []
        self._log = TransactionLog()

        if starting_cash > 0:
            self.deposit(starting_cash)

    # read-only properties
    def get_portfolio_id(self):
        return self._portfolio_id

    def get_client_id(self):
        return self._client_id

    def get_cash_balance(self):
        return self._cash_balance

    def get_net_balance(self):
        return self._net_balance

    def get_holdings(self):
        return dict(self._holdings)

    def get_average_prices(self):
        return dict(self._average_prices)

    def get_notes(self):
        return list(self._notes)

    # helper methods
    def _record(self, transaction_type, total_amount, ticker=None, shares=0, price=0.0):
        transaction = Transaction(self._portfolio_id, transaction_type, total_amount, ticker, shares, price)
        self._log.add_transaction(transaction)
        return transaction

    def _check_shares(self, shares):
        if not isinstance(shares, int) or shares <= 0:
            raise ValueError("Shares must be a positive whole number.")

    def _get_dividends(self):
        total = 0.0
        for transaction in self._log.get_transactions_by_type(Transaction.DIVIDEND):
            total += transaction.get_total_amount()
        return total

    def _get_net_contributions(self):
        deposits = sum(t.get_total_amount() for t in self._log.get_transactions_by_type(Transaction.DEPOSIT))
        withdrawals = sum(t.get_total_amount() for t in self._log.get_transactions_by_type(Transaction.WITHDRAW))
        return deposits - withdrawals

    # cash
    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        amount = round(amount, 2)
        self._cash_balance += amount
        return self._record(Transaction.DEPOSIT, amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        amount = round(amount, 2)
        if amount > self._cash_balance:
            raise ValueError("Not enough cash to withdraw that amount.")
        self._cash_balance -= amount
        return self._record(Transaction.WITHDRAW, amount)

    # trading
    def buy(self, stock, shares):
        self._check_shares(shares)
        ticker = stock.ticker
        price = stock.get_latest_Price()

        if not self.can_afford(price, shares):
            raise ValueError(f"Not enough cash to buy {shares} shares of {ticker}.")

        cost = round(price * shares, 2)

        old_shares = self._holdings.get(ticker, 0)
        old_average = self._average_prices.get(ticker, 0.0)
        new_shares = old_shares + shares
        self._average_prices[ticker] = (old_shares * old_average + cost) / new_shares

        self._holdings[ticker] = new_shares
        self._cash_balance -= cost
        return self._record(Transaction.BUY, cost, ticker, shares, price)

    def sell(self, stock, shares):
        self._check_shares(shares)
        ticker = stock.ticker

        if not self.has_shares(ticker, shares):
            raise ValueError(f"Not enough shares of {ticker} to sell {shares}.")

        price = stock.get_latest_Price()
        proceeds = round(price * shares, 2)

        self._holdings[ticker] -= shares
        if self._holdings[ticker] == 0:
            del self._holdings[ticker]
            del self._average_prices[ticker]

        self._cash_balance += proceeds
        return self._record(Transaction.SELL, proceeds, ticker, shares, price)

    # dividends
    def pay_dividend(self, ticker, amount_per_share):
        """Add (dividend per share x shares owned) to cash."""
        shares = self._holdings.get(ticker, 0)
        if shares == 0:
            raise ValueError(f"Portfolio {self._portfolio_id} doesn't own any {ticker}.")
        if amount_per_share <= 0:
            raise ValueError("Dividend per share must be positive.")
        total = round(shares * amount_per_share, 2)
        self._cash_balance += total
        return self._record(Transaction.DIVIDEND, total, ticker, shares, amount_per_share)

    def can_afford(self, price, shares):
        return price * shares <= self._cash_balance

    def has_shares(self, ticker, shares):
        return self._holdings.get(ticker, 0) >= shares

    # history
    def get_transactions(self):
        return self._log.get_transactions()

    # performance
    def can_value(self, market):
        """True when the market has a current price for every stock held."""
        for ticker in self._holdings:
            stock = market.stocks.get(ticker)
            if stock is None or stock.get_latest_Price() is None:
                return False
        return True

    def update_net_balance(self, market):
        stock_value = 0.0
        for ticker, shares in self._holdings.items():
            stock_value += shares * market.get_stock(ticker).get_latest_Price()
        self._net_balance = round(self._cash_balance + stock_value, 2)
        return self._net_balance

    def get_profit_loss(self, market):
        return round(self.update_net_balance(market) - self._get_net_contributions(), 2)

    def get_percent_return(self, market):
        contributed = self._get_net_contributions()
        if contributed <= 0:
            return 0.0
        return round(self.get_profit_loss(market) / contributed * 100, 2)

    def get_health_status(self, percent):
        if percent >= 10:
            return "Strong"
        elif percent >= 0:
            return "Stable"
        elif percent > -10:
            return "Weak"
        else:
            return "Critical"

    def get_health(self, market):
        value = self.update_net_balance(market)
        percent = self.get_percent_return(market)
        stock_value = value - self._cash_balance

        largest_ticker = None
        largest_value = 0.0
        days_change = 0.0
        for ticker, shares in self._holdings.items():
            stock = market.get_stock(ticker)
            holding_value = shares * stock.get_latest_Price()
            if holding_value > largest_value:
                largest_ticker = ticker
                largest_value = holding_value
            history = stock.get_price_History()
            if history and len(history) >= 2:
                days_change += shares * (stock.get_latest_Price() - history[-2])

        return {
            "status": self.get_health_status(percent),
            "value": value,
            "cash": self._cash_balance,
            "stock_value": round(stock_value, 2),
            "contributed": round(self._get_net_contributions(), 2),
            "profit_loss": self.get_profit_loss(market),
            "percent": percent,
            "dividends": round(self._get_dividends(), 2),
            "holdings": len(self._holdings),
            "largest_ticker": largest_ticker,
            "largest_value": round(largest_value, 2),
            "days_change": round(days_change, 2),
        }

    def get_health_summary(self, market):
        value = self.update_net_balance(market)
        profit_loss = self.get_profit_loss(market)
        percent = self.get_percent_return(market)
        status = self.get_health_status(percent)

        return (f"Portfolio {self._portfolio_id} ({status})\n"
                f"  Cash:        ${self._cash_balance:,.2f}\n"
                f"  Total value: ${value:,.2f}\n"
                f"  Profit/Loss: ${profit_loss:,.2f} ({percent:+.2f}%)\n"
                f"  Holdings:    {self._holdings if self._holdings else 'none'}")

    # notes
    def add_note(self, note):
        if not note or not note.strip():
            raise ValueError("Note cannot be empty.")
        self._notes.append(note.strip())

    def remove_note(self, index):
        if index < 0 or index >= len(self._notes):
            raise ValueError("That note doesn't exist.")
        self._notes.pop(index)

    # saving and loading
    def to_dict(self):
        return {
            "ClientID": self._client_id,
            "CashBalance": self._cash_balance,
            "NetBalance": self._net_balance,
            "Holdings": dict(self._holdings),
            "AveragePrices": dict(self._average_prices),
            "Notes": list(self._notes),
        }

    # loading
    def restore(self, cash_balance, net_balance, holdings, average_prices, notes, transactions):
        """Put back a saved portfolio's data without recording new transactions."""
        if cash_balance < 0:
            raise ValueError(f"Portfolio {self._portfolio_id} has a negative cash balance.")
        self._cash_balance = cash_balance
        self._net_balance = net_balance
        self._holdings = dict(holdings)
        self._average_prices = dict(average_prices)
        self._notes = list(notes)
        for transaction in transactions:
            self._log.add_transaction(transaction)

    def __str__(self):
        return f"Portfolio {self._portfolio_id} (client {self._client_id}): ${self._cash_balance:,.2f} cash"