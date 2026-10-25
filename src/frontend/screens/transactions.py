from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Input, Label

from frontend.base import FieldInput, WorkWithScreen
from frontend.queries import filter_transactions, money, right

FILTERS = [("portfolio", "Portfolio"), ("client", "Client"),
           ("ticker", "Ticker"), ("kind", "Type")]


class TransactionMenu(WorkWithScreen):
    """WRKTRN - transaction history, filterable like WRKTRN PFL(P001) TYPE(BUY)."""

    SCREEN_ID = "WRKTRN"
    SCREEN_TITLE = "Work with Transactions"
    FKEYS = "F3=Main menu   F5=Refresh   F12=Cancel   PgUp/PgDn=Page"
    OPTIONS = {"5": "Portfolio", "6": "Client", "7": "Stock"}
    COLUMNS = [("id", "Txn"), ("when", "Date/time"), ("type", "Type"),
               ("pf", "Portfolio"), ("cli", "Client"), ("ticker", "Ticker"),
               ("shares", "Shares"), ("price", "Price"), ("amount", "Amount")]
    WIDE_COLUMNS = frozenset({"cli"})

    def __init__(self, portfolio="", client="", ticker="", kind=""):
        super().__init__()
        self.filters = {"portfolio": portfolio, "client": client,
                        "ticker": ticker, "kind": kind}
        self.by_id = {}

    def compose_top(self) -> ComposeResult:
        with Horizontal(classes="filters"):
            yield Label("Filter by:", classes="label")
            for key, label in FILTERS:
                yield Label(" " + label + " ", classes="label")
                yield FieldInput(self.filters[key], id="flt-" + key, classes="filter")

    def load_rows(self):
        txns = filter_transactions(self.broker, **self.filters)
        self.by_id = {t.txn_id: t for t in txns}
        for t in txns:
            yield t.txn_id, (
                t.txn_id, t.timestamp.strftime("%m/%d/%y %H:%M:%S" if self.wide else "%m/%d %H:%M"),
                t.type,
                t.portfolio_id, t.client_id, t.ticker or "",
                right(t.shares) if t.shares else "", right(money(t.price)) if t.price else "",
                right(money(t.amount)))

    def read_filters(self):
        return {key: self.query_one("#flt-" + key, Input).value.strip().upper()
                for key, _ in FILTERS}

    def enter_pressed(self):
        filters = self.read_filters()
        if filters != self.filters or (self.focused and self.focused.id
                                       and self.focused.id.startswith("flt-")):
            self.filters = filters
            self.page = 0
            self.refresh_data()
            active = ["{}({})".format(k.upper(), v) for k, v in filters.items() if v]
            self.message("{} transaction(s){}.".format(
                len(self.rows), " for " + " ".join(active) if active else ""))
            if self.rows:
                self.query_one("#opt-0", Input).focus()
            return
        super().enter_pressed()

    def run_option(self, option, key):
        t = self.by_id[key]
        if option == "5":
            self.run_command("DSPPF PFL({})".format(t.portfolio_id))
        elif option == "6":
            self.run_command("DSPCLI CLI({})".format(t.client_id))
        elif t.ticker:
            self.run_command("DSPSTK STK({})".format(t.ticker))
        else:
            self.error("Transaction {} is a cash movement, no stock to display.".format(key))
