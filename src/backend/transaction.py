import uuid
from datetime import datetime

class Transaction:
   
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"
    BUY = "BUY"
    SELL = "SELL"
    DIVIDEND = "DIVIDEND"
    VALID_TYPES = (DEPOSIT, WITHDRAW, BUY, SELL, DIVIDEND)

    def __init__(self, portfolio_id, transaction_type, total_amount,
                 ticker=None, shares=0, price=0.0, transaction_id=None, timestamp=None):
        if transaction_type not in Transaction.VALID_TYPES:
            raise ValueError(f"Unknown transaction type: {transaction_type}")
        
        self._transaction_id = transaction_id or uuid.uuid4().hex[:8]
        self._portfolio_id = portfolio_id
        self._type = transaction_type
        self._ticker = ticker
        self._shares = shares
        self._price = price
        self._total_amount = total_amount
        self._timestamp = timestamp or datetime.now()

    # read-only properties
    def get_transaction_id(self):
        return self._transaction_id

    def get_portfolio_id(self):
        return self._portfolio_id

    def get_type(self):
        return self._type

    def get_ticker(self):
        return self._ticker

    def get_shares(self):
        return self._shares

    def get_price(self):
        return self._price

    def get_total_amount(self):
        return self._total_amount

    def get_timestamp(self):
        return self._timestamp

    # methods
    def get_details(self):
        time = self._timestamp.strftime("%Y-%m-%d %H:%M:%S")
        if self._ticker is None:
            return (f"[{time}] {self._type}: ${self._total_amount:,.2f} "
                    f"(portfolio {self._portfolio_id})")
        return (f"[{time}] {self._type} {self._shares} {self._ticker} "
                f"@ ${self._price:,.2f} = ${self._total_amount:,.2f} "
                f"(portfolio {self._portfolio_id})")

    # saving and loading
    def to_dict(self):
        return {
            "TransactionID": self._transaction_id,
            "PortfolioID": self._portfolio_id,
            "Type": self._type,
            "Ticker": self._ticker,
            "Shares": self._shares,
            "Price": self._price,
            "TotalAmount": self._total_amount,
            "Timestamp": self._timestamp.isoformat(),
        }

    def __str__(self):
        return self.get_details()import uuid
from datetime import datetime

class Transaction:
   
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"
    BUY = "BUY"
    SELL = "SELL"
    DIVIDEND = "DIVIDEND"
    VALID_TYPES = (DEPOSIT, WITHDRAW, BUY, SELL, DIVIDEND)

    def __init__(self, portfolio_id, transaction_type, total_amount,
                 ticker=None, shares=0, price=0.0, transaction_id=None, timestamp=None):
        if transaction_type not in Transaction.VALID_TYPES:
            raise ValueError(f"Unknown transaction type: {transaction_type}")
        
        self._transaction_id = transaction_id or uuid.uuid4().hex[:8]
        self._portfolio_id = portfolio_id
        self._type = transaction_type
        self._ticker = ticker
        self._shares = shares
        self._price = price
        self._total_amount = total_amount
        self._timestamp = timestamp or datetime.now()

    # read-only properties
    def get_transaction_id(self):
        return self._transaction_id

    def get_portfolio_id(self):
        return self._portfolio_id

    def get_type(self):
        return self._type

    def get_ticker(self):
        return self._ticker

    def get_shares(self):
        return self._shares

    def get_price(self):
        return self._price

    def get_total_amount(self):
        return self._total_amount

    def get_timestamp(self):
        return self._timestamp

    # methods
    def get_details(self):
        time = self._timestamp.strftime("%Y-%m-%d %H:%M:%S")
        if self._ticker is None:
            return (f"[{time}] {self._type}: ${self._total_amount:,.2f} "
                    f"(portfolio {self._portfolio_id})")
        return (f"[{time}] {self._type} {self._shares} {self._ticker} "
                f"@ ${self._price:,.2f} = ${self._total_amount:,.2f} "
                f"(portfolio {self._portfolio_id})")

    # saving and loading
    def to_dict(self):
        return {
            "TransactionID": self._transaction_id,
            "PortfolioID": self._portfolio_id,
            "Type": self._type,
            "Ticker": self._ticker,
            "Shares": self._shares,
            "Price": self._price,
            "TotalAmount": self._total_amount,
            "Timestamp": self._timestamp.isoformat(),
        }

    def __str__(self):
        return self.get_details()