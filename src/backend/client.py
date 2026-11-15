from datetime import datetime
from .transaction import Transaction

class Client:
    def __init__(self, client_id, name, email, account_created=None):
        if not name or not name.strip():
            raise ValueError("Client name cannot be empty.")
        if not email or "@" not in email:
            raise ValueError("Client email is not valid.")

        self._client_id = client_id
        self._name = name.strip()
        self._email = email.strip()
        self._account_created = account_created or datetime.now()
        self._portfolios = []

    # read-only properties
    def get_client_id(self):
        return self._client_id

    def get_name(self):
        return self._name

    def get_email(self):
        return self._email

    def get_account_created(self):
        return self._account_created

    # methods
    def add_portfolio(self, portfolio):
        if portfolio.get_client_id() != self._client_id:
            raise ValueError("That portfolio belongs to a different client.")
        for existing in self._portfolios:
            if existing.get_portfolio_id() == portfolio.get_portfolio_id():
                raise ValueError("This client already has that portfolio.")
        self._portfolios.append(portfolio)

    def get_portfolios(self):
        return list(self._portfolios)

    def remove_portfolio(self, portfolio_id):
        for portfolio in self._portfolios:
            if portfolio.get_portfolio_id() == portfolio_id:
                self._portfolios.remove(portfolio)
                return

    def get_transactions(self):
        all_transactions = []
        for portfolio in self._portfolios:
            all_transactions.extend(portfolio.get_transactions())
        all_transactions.sort(key=Transaction.get_timestamp)
        return all_transactions

    def get_summary(self):
        total_cash = sum(p.get_cash_balance() for p in self._portfolios)
        created = self._account_created.strftime("%Y-%m-%d")
        return (f"Client {self._client_id}: {self._name} <{self._email}>\n"
                f"  Joined:     {created}\n"
                f"  Portfolios: {len(self._portfolios)}\n"
                f"  Total cash: ${total_cash:,.2f}")

    # saving
    def to_dict(self):
        return {
            "Name": self._name,
            "Email": self._email,
            "AccountCreated": self._account_created.isoformat(),
        }

    def __str__(self):
        return f"{self._name} ({self._client_id})"