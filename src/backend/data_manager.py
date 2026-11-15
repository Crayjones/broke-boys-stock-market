import json
import os
from datetime import datetime

from .client import Client
from .portfolio import Portfolio
from .transaction import Transaction

# The data/saves folder in the main project folder
DEFAULT_SAVE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "saves")

class SaveInfo:
    def __init__(self, name, saved_at, auto=False, description="", clients=0,
                 portfolios=0, value=0.0, problem=None):
        self._name = name
        self._saved_at = saved_at
        self._auto = auto
        self._description = description
        self._clients = clients
        self._portfolios = portfolios
        self._value = value
        self._problem = problem

    def get_name(self):
        return self._name

    def get_saved_at(self):
        return self._saved_at

    def is_auto(self):
        return self._auto

    def get_description(self):
        return self._description

    def get_client_count(self):
        return self._clients

    def get_portfolio_count(self):
        return self._portfolios

    def get_value(self):
        return self._value

    def get_problem(self):
        return self._problem


class LoadReport:
    def __init__(self, name, saved_at, saved_values):
        self._name = name
        self._saved_at = saved_at
        self._saved_values = saved_values  # portfolio_id: value when saved

    def get_name(self):
        return self._name

    def get_saved_at(self):
        return self._saved_at

    def get_saved_value(self, portfolio_id):
        return self._saved_values.get(portfolio_id)

    def get_saved_total(self):
        total = 0
        for value in self._saved_values.values():
            total += value
        return round(total, 2)

class DataManager:
    AUTOSAVE_NAME = "AUTOSAVE"

    def __init__(self, save_dir=None):
        if save_dir is None:
            save_dir = DEFAULT_SAVE_DIR
        self._save_dir = save_dir

    def normalize_name(self, name):
        name = (name or "").strip().upper()
        if len(name) < 1 or len(name) > 20:
            raise ValueError("Save name must be 1-20 letters, digits, - or _.")
        for character in name:
            if not (character.isalnum() or character in "-_"):
                raise ValueError("Save name must be 1-20 letters, digits, - or _.")
        return name

    def _path(self, name):
        return os.path.join(self._save_dir, self.normalize_name(name) + ".json")

    def exists(self, name):
        return os.path.isfile(self._path(name))

    def _read(self, path):
        with open(path) as file:
            return json.load(file)

    def _write(self, path, data):
        os.makedirs(self._save_dir, exist_ok=True)
        with open(path, "w") as file:
            json.dump(data, file, indent=2)

    # listing
    def list_saves(self):
        saves = []
        if not os.path.isdir(self._save_dir):
            return saves

        for file_name in os.listdir(self._save_dir):
            if not file_name.endswith(".json"):
                continue
            name = file_name[:-5].upper()  # drop ".json"
            path = os.path.join(self._save_dir, file_name)
            try:
                saves.append(self._summarize(name, self._read(path)))
            except Exception as error:
                modified = datetime.fromtimestamp(os.path.getmtime(path))
                saves.append(SaveInfo(name, modified, problem=str(error)))

        saves.sort(key=saved_time, reverse=True)
        return saves

    def _summarize(self, name, data):
        value = 0
        for portfolio_data in data["portfolios"].values():
            value += portfolio_data["NetBalance"]
        return SaveInfo(name, datetime.fromisoformat(data["SavedAt"]),
                        auto=data["AutoSave"],
                        description=data["Description"],
                        clients=len(data["clients"]),
                        portfolios=len(data["portfolios"]),
                        value=round(value, 2))

    # saving
    def save(self, broker, name, description="", overwrite=False):
        name = self.normalize_name(name)
        if name == self.AUTOSAVE_NAME:
            raise ValueError(f"{self.AUTOSAVE_NAME} is reserved for automatic saves.")
        if self.exists(name) and not overwrite:
            raise ValueError(f"Save {name} already exists.")
        return self._save(broker, name, description, False)

    def autosave(self, broker):
        return self._save(broker, self.AUTOSAVE_NAME, "Automatic save", True)

    def _save(self, broker, name, description, auto):
        broker.revalue_portfolios()  # save each portfolio's value at today's prices

        clients = {}
        for client in broker.get_clients():
            clients[client.get_client_id()] = client.to_dict()

        portfolios = {}
        transactions = []
        for portfolio in broker.get_portfolios():
            portfolios[portfolio.get_portfolio_id()] = portfolio.to_dict()
            for transaction in portfolio.get_transactions():
                transactions.append(transaction.to_dict())

        data = {
            "SaveName": name,
            "AutoSave": auto,
            "SavedAt": datetime.now().isoformat(),
            "Description": description.strip(),
            "clients": clients,
            "portfolios": portfolios,
            "transactions": transactions,
            "watchlist": broker.get_watchlist(),
        }
        self._write(self._path(name), data)
        return self._summarize(name, data)

    # loading
    def load(self, broker, name):
        name = self.normalize_name(name)
        if not self.exists(name):
            raise ValueError(f"Save {name} not found.")
        try:
            data = self._read(self._path(name))

            clients = []
            for client_id, client_data in data["clients"].items():
                clients.append(client_from_dict(client_id, client_data))

            portfolios = []
            saved_values = {}
            for portfolio_id, portfolio_data in data["portfolios"].items():
                portfolios.append(portfolio_from_dict(portfolio_id, portfolio_data,
                                                      data["transactions"]))
                saved_values[portfolio_id] = portfolio_data["NetBalance"]

            report = LoadReport(name, datetime.fromisoformat(data["SavedAt"]), saved_values)
            # Saves made before the watchlist existed load with an empty one.
            watchlist = data.get("watchlist", [])
            broker.load_state(clients, portfolios, watchlist)
        except Exception as error:
            raise ValueError(f"Save {name} can't be loaded: {error}")
        return report

    def load_latest(self, broker):
        problems = []
        for info in self.list_saves():
            if info.get_problem():
                problems.append(f"{info.get_name()}: {info.get_problem()}")
                continue
            try:
                return self.load(broker, info.get_name()), problems
            except ValueError as error:
                problems.append(str(error))
        return None, problems

    # deleting
    def delete(self, name):
        if not self.exists(name):
            raise ValueError(f"Save {self.normalize_name(name)} not found.")
        os.remove(self._path(name))


# helpers
def saved_time(info):
    return info.get_saved_at()

def client_from_dict(client_id, data):
    return Client(client_id, data["Name"], data["Email"],
                  account_created=datetime.fromisoformat(data["AccountCreated"]))

def transaction_from_dict(data):
    return Transaction(data["PortfolioID"], data["Type"], data["TotalAmount"],
                       ticker=data["Ticker"], shares=data["Shares"], price=data["Price"],
                       transaction_id=data["TransactionID"],
                       timestamp=datetime.fromisoformat(data["Timestamp"]))

def portfolio_from_dict(portfolio_id, data, all_transactions):
    transactions = []
    for transaction_data in all_transactions:
        if transaction_data["PortfolioID"] == portfolio_id:
            transactions.append(transaction_from_dict(transaction_data))

    portfolio = Portfolio(portfolio_id, data["ClientID"])
    portfolio.restore(data["CashBalance"], data["NetBalance"], data["Holdings"],
                      data["AveragePrices"], data["Notes"], transactions)
    return portfolio