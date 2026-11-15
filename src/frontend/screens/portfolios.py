from math import isfinite

from textual.app import ComposeResult
from textual.binding import Binding
from textual.widgets import Static

from frontend.base import ConfirmScreen, EntryScreen, Field, WorkWithScreen
from frontend.screens.health import status_text
from frontend.queries import (client_name, holdings_value, leader, money, price_of,
                              right, total_value)


class PortfolioMenu(WorkWithScreen):
    """WRKPF - every portfolio in the brokerage (optionally one client's)."""

    SCREEN_ID = "WRKPF"
    SCREEN_TITLE = "Work with Portfolios"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Create portfolio   F12=Cancel"
    OPTIONS = {"4": "Delete", "5": "Work with", "6": "Buy", "7": "Notes", "8": "Transactions",
               "9": "Health"}
    COLUMNS = [("id", "Portfolio"), ("client", "Client"), ("owner", "Owner"),
               ("cash", "Cash"), ("invested", "Invested"), ("total", "Total value"),
               ("health", "Health")]

    def __init__(self, client_id: str = ""):
        super().__init__()
        self.client_id = client_id

    def compose_top(self) -> ComposeResult:
        if self.client_id:
            yield Static(leader("Client") + "  {} {}".format(
                self.client_id, client_name(self.app.broker, self.client_id)), classes="details")

    def load_rows(self):
        for p in self.broker.master_portfolio.get_portfolios():
            if self.client_id and p.client_id != self.client_id:
                continue
            invested = holdings_value(self.broker, p)
            health = self.broker.get_portfolio_health(p.portfolio_id)
            yield p.portfolio_id, (
                p.portfolio_id, p.client_id, client_name(self.broker, p.client_id),
                right(money(p.cash)), right(money(invested)), right(money(total_value(self.broker, p))),
                status_text(health["status"]) if health else "N/A")

    def run_option(self, option, key):
        if option == "4":
            confirm_delete_portfolio(self, key, self.refresh_with_message)
            return
        command = {"5": "DSPPF PFL({})", "6": "BUY PFL({})", "7": "WRKNOTE PFL({})",
                   "8": "WRKTRN PFL({})", "9": "DSPHLT PFL({})"}[option]
        self.run_command(command.format(key))

    def action_create(self):
        self.run_command("CRTPF CLI({})".format(self.client_id) if self.client_id else "CRTPF")


class PortfolioScreen(WorkWithScreen):
    """DSPPF - one portfolio: cash, holdings and the actions you can take."""

    SCREEN_ID = "DSPPF"
    SCREEN_TITLE = "Work with Portfolio"
    FKEYS = ("F3=Main menu  F5=Refresh  F6=Buy  F7=Sell  F8=Deposit  F9=Withdraw  "
             "F10=Transactions  F11=Delete  F12=Cancel")
    OPTIONS = {"2": "Stock details", "6": "Buy more", "7": "Sell"}
    COLUMNS = [("ticker", "Ticker"), ("name", "Company"), ("shares", "Shares"),
               ("price", "Price"), ("value", "Market value"), ("pct", "% of total")]
    EMPTY_TEXT = "(No holdings. Press F6 to buy.)"

    BINDINGS = [
        Binding("f6", "trade('BUY')", show=False, priority=True),
        Binding("f7", "trade('SELL')", show=False, priority=True),
        Binding("f8", "cash('DEPOSIT')", show=False, priority=True),
        Binding("f9", "cash('WITHDRAW')", show=False, priority=True),
        Binding("f10", "transactions", show=False, priority=True),
        Binding("f11", "delete", show=False, priority=True),
    ]

    def __init__(self, portfolio_id: str):
        super().__init__()
        self.portfolio_id = portfolio_id

    @property
    def portfolio(self):
        return self.broker.master_portfolio.find_portfolio(self.portfolio_id)

    def compose_top(self) -> ComposeResult:
        yield Static("", id="details", classes="details")

    def refresh_data(self):
        p = self.portfolio
        if p is None:  # deleted from another screen
            self.query_one("#details", Static).update(
                "Portfolio {} has been deleted. Press F12 to go back.".format(self.portfolio_id))
            self.EMPTY_TEXT = ""
            super().refresh_data()
            return
        invested = holdings_value(self.broker, p)
        self.query_one("#details", Static).update("\n".join([
            leader("Portfolio") + "  " + p.portfolio_id,
            leader("Owner") + "  {} {}".format(p.client_id, client_name(self.broker, p.client_id)),
            leader("Available cash") + "  " + money(p.cash),
            leader("Holdings value") + "  " + money(invested),
            leader("Total value") + "  " + money(total_value(self.broker, p)),
        ]))
        super().refresh_data()

    def load_rows(self):
        p = self.portfolio
        if p is None:
            return
        total = total_value(self.broker, p)
        if total == 0:
            total = 1
        for ticker, shares in sorted(p.holdings.items()):
            stock = self.broker.market.get_stock(ticker)
            price = price_of(self.broker, ticker)
            value = shares * price if price is not None else None
            yield ticker, (ticker, stock.name if stock else "?", right(shares),
                           right(money(price)), right(money(value)),
                           right("{:.1f}%".format(value / total * 100)
                                 if value is not None and total is not None else "N/A"))

    def run_option(self, option, key):
        command = {
            "2": "DSPSTK STK({ticker})",
            "6": "BUY PFL({pid}) STK({ticker})",
            "7": "SELL PFL({pid}) STK({ticker})",
        }[option]
        self.run_command(command.format(pid=self.portfolio_id, ticker=key))

    def action_trade(self, action):
        ticker = self.current_key() if action == "SELL" else None
        command = "{} PFL({})".format(action, self.portfolio_id)
        self.run_command(command + (" STK({})".format(ticker) if ticker else ""))

    def action_cash(self, kind):
        self.run_command("{} PFL({})".format(kind, self.portfolio_id))

    def action_transactions(self):
        self.run_command("WRKTRN PFL({})".format(self.portfolio_id))

    def action_delete(self):
        confirm_delete_portfolio(self, self.portfolio_id, self.close_after_delete)

    def close_after_delete(self, text):
        """The portfolio is gone, so go back to the previous screen."""
        self.app.pop_screen()
        self.app.screen.message(text)


def describe_holdings(holdings) -> str:
    """'AAPL 10, KO 5' (or a count if that's too long)."""
    if not holdings:
        return "None"
    parts = []
    for ticker, shares in sorted(holdings.items()):
        parts.append("{} {}".format(ticker, shares))
    text = ", ".join(parts)
    if len(text) > 40:
        text = "{} different stocks".format(len(holdings))
    return text


def confirm_delete_portfolio(screen, portfolio_id, after_delete):
    """Show what will be lost, delete the portfolio if Enter is pressed, then call
    after_delete(message)."""
    broker = screen.broker
    p = broker.master_portfolio.find_portfolio(portfolio_id)
    if p is None:
        screen.error("Portfolio {} no longer exists.".format(portfolio_id))
        return

    lines = [
        leader("Portfolio") + "  " + p.portfolio_id,
        leader("Owner") + "  {} {}".format(p.client_id, client_name(broker, p.client_id)),
        leader("Available cash") + "  " + money(p.cash),
        leader("Stocks held") + "  " + describe_holdings(p.holdings),
        leader("Total value") + "  " + money(total_value(broker, p)),
        "",
    ]
    if p.cash > 0 or p.holdings:
        lines.append("WARNING: The cash and stocks in this portfolio will be deleted with it.")
        lines.append("They are not moved anywhere else.")
    lines.append("Its transaction history is deleted too. This can't be undone.")

    def delete(ok):
        if not ok:
            return
        try:
            broker.delete_portfolio(portfolio_id)
        except ValueError as exc:
            screen.error(str(exc))
            return
        after_delete("Portfolio {} deleted.".format(portfolio_id))

    screen.app.push_screen(ConfirmScreen("DLTPF", "Confirm Delete of Portfolio", lines),
                           callback=delete)


def create_portfolio_form(broker, client_id: str = "") -> EntryScreen:
    def submit(values):
        amount = parse_amount(values["deposit"], allow_zero=True)
        portfolio = broker.create_portfolio(values["client"].upper())
        if amount:
            broker.deposit(portfolio.portfolio_id, amount)
        return "Portfolio {} created for {}.".format(portfolio.portfolio_id, portfolio.client_id)

    return EntryScreen("CRTPF", "Create Portfolio", [
        Field("client", "Client ID", client_id, "e.g. C001"),
        Field("deposit", "Opening deposit", "0.00", "optional"),
    ], submit)


def cash_form(broker, portfolio_id: str, kind: str, amount: str = "") -> EntryScreen:
    portfolio = broker.master_portfolio.find_portfolio(portfolio_id)

    def submit(values):
        value = parse_amount(values["amount"])
        if kind == "DEPOSIT":
            broker.deposit(portfolio_id, value)
            return "Deposited {} to {}.".format(money(value), portfolio_id)
        broker.withdraw(portfolio_id, value)
        return "Withdrew {} from {}.".format(money(value), portfolio_id)

    title = "Deposit Cash" if kind == "DEPOSIT" else "Withdraw Cash"
    return EntryScreen(kind, title, [
        Field("portfolio", "Portfolio", portfolio_id, readonly=True),
        Field("cash", "Available cash", money(portfolio.cash), readonly=True),
        Field("amount", "Amount", amount, "dollars, e.g. 500.00"),
    ], submit)


def parse_amount(text: str, allow_zero: bool = False) -> float:
    try:
        value = round(float(text.replace(",", "").replace("$", "") or "0"), 2)
    except ValueError:
        raise ValueError("Amount '{}' is not a number.".format(text))
    if not isfinite(value):
        raise ValueError("Amount must be a finite number.")
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError("Amount must be greater than zero.")
    return value
