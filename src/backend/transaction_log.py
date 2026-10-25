from .transaction import Transaction

class TransactionLog:
    def __init__(self):
        self._transactions = []

    def add_transaction(self, transaction):
        if not isinstance(transaction, Transaction):
            raise TypeError("Only Transaction objects can be added to the log.")
        self._transactions.append(transaction)

    def get_transactions(self):
        return list(self._transactions)

    def get_transactions_by_type(self, transaction_type):
        transaction_type = transaction_type.upper()
        return [t for t in self._transactions if t.get_type() == transaction_type]

    def get_transactions_between(self, start, end):
        return [t for t in self._transactions
                if start <= t.get_timestamp().date() <= end]

    def __len__(self):
        return len(self._transactions)