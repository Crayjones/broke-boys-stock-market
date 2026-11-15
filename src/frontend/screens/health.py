"""Portfolio health (user story 14): DSPHLT shows how a portfolio is doing so the
broker can evaluate its performance."""

from rich.text import Text
from textual.app import ComposeResult
from textual.widgets import Static

from frontend.base import IBMScreen
from frontend.queries import client_name, leader, money, signed

GOOD = "#4ce64c"
BAD = "#ff5f5f"


def status_text(status) -> Text:
    """Strong/Stable in green, Weak/Critical in red."""
    if status in ("Strong", "Stable"):
        return Text(status, style=GOOD)
    return Text(status, style=BAD)


def percent_of(part, whole) -> str:
    if not whole:
        return ""
    return " ({:.1f}% of value)".format(part / whole * 100)


class HealthScreen(IBMScreen):
    """DSPHLT - health summary for one portfolio."""

    SCREEN_ID = "DSPHLT"
    SCREEN_TITLE = "Portfolio Health"
    FKEYS = "F3=Main menu   F5=Refresh   F12=Cancel"

    def __init__(self, portfolio_id: str):
        super().__init__()
        self.portfolio_id = portfolio_id

    def compose_body(self) -> ComposeResult:
        yield Static("", id="details", classes="details")
        yield Static("", id="legend", classes="legend")

    def refresh_data(self):
        p = self.broker.master_portfolio.find_portfolio(self.portfolio_id)
        details = self.query_one("#details", Static)
        if p is None:
            details.update("Portfolio {} no longer exists.".format(self.portfolio_id))
            return

        health = self.broker.get_portfolio_health(self.portfolio_id)
        if health is None:
            details.update("Waiting for stock prices. Press F5 to refresh.")
            return

        largest = "None"
        if health["largest_ticker"]:
            largest = "{}, {}{}".format(health["largest_ticker"], money(health["largest_value"]),
                                        percent_of(health["largest_value"], health["value"]))

        lines = [
            Text(leader("Portfolio") + "  {}   Owner: {} {}".format(
                p.portfolio_id, p.client_id, client_name(self.broker, p.client_id))),
            Text.assemble(leader("Health") + "  ", status_text(health["status"])),
            Text(""),
            Text(leader("Total value") + "  " + money(health["value"])),
            Text(leader("Cash") + "  " + money(health["cash"])
                 + percent_of(health["cash"], health["value"])),
            Text(leader("Stocks") + "  " + money(health["stock_value"])
                 + percent_of(health["stock_value"], health["value"])),
            Text(leader("Money put in") + "  " + money(health["contributed"])
                 + "  (deposits minus withdrawals)"),
            Text.assemble(leader("Profit / loss") + "  ",
                          signed(health["profit_loss"], health["percent"])),
            Text(leader("Dividends received") + "  " + money(health["dividends"])),
            Text.assemble(leader("Change today") + "  ", signed(health["days_change"])),
            Text(""),
            Text(leader("Stocks held") + "  {}".format(health["holdings"])),
            Text(leader("Largest holding") + "  " + largest),
        ]
        details.update(Text("\n").join(lines))
        self.query_one("#legend", Static).update(
            "  Health is based on the return: Strong 10% or more, Stable 0% to 10%,\n"
            "  Weak 0% to -10%, Critical below -10%.")

    def action_refresh_screen(self):
        self.refresh_data()
        self.message("Health refreshed.")

    def refresh_quotes(self):
        self.refresh_data()
