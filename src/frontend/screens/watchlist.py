"""Watchlist (user story 23): WRKWCH lists the stocks the broker picked out with
their live prices, so they can decide if one is worth investing in. ADDWCH adds
a stock."""

from frontend.base import EntryScreen, Field, WorkWithScreen
from frontend.queries import money, right, signed


class WatchlistScreen(WorkWithScreen):
    """WRKWCH - Work with watchlist."""

    SCREEN_ID = "WRKWCH"
    SCREEN_TITLE = "Work with Watchlist"
    FKEYS = "F3=Main menu   F5=Refresh prices   F6=Add stock   F12=Cancel"
    OPTIONS = {"2": "Display", "4": "Remove", "6": "Buy"}
    REFRESH_SUCCESS = "Prices refreshed."
    COLUMNS = [("ticker", "Ticker"), ("name", "Company"), ("price", "Price"),
               ("change", "Change")]
    EMPTY_TEXT = "(Your watchlist is empty. Press F6 to add a stock.)"

    def load_rows(self):
        for stock in self.broker.get_watchlist():
            yield stock.ticker, (stock.ticker, stock.name, right(money(stock.price)),
                                 signed(stock.change, stock.change_pct))

    def run_option(self, option, key):
        if option == "2":
            self.run_command("DSPSTK STK({})".format(key))
        elif option == "6":
            self.run_command("BUY STK({})".format(key))
        else:
            try:
                self.broker.remove_from_watchlist(key)
            except ValueError as exc:
                self.error(str(exc))
                return
            self.refresh_data()
            self.message("{} removed from the watchlist.".format(key))

    def action_create(self):
        self.run_command("ADDWCH")

    def action_refresh_screen(self):
        self.app.refresh_stock_prices(self)

    def refresh_quotes(self):
        """Prices moved (the app checks every 2 seconds): redraw them."""
        self.save_page_options()
        pending = self.pending.copy()
        self.refresh_data()
        self.pending = pending
        self.render_page()


def add_to_watchlist_form(broker, ticker: str = "") -> EntryScreen:
    """ADDWCH - add a stock to the watchlist."""

    def submit(values):
        broker.add_to_watchlist(values["ticker"])
        return "{} added to the watchlist.".format(values["ticker"].strip().upper())

    return EntryScreen("ADDWCH", "Add Stock to Watchlist", [
        Field("ticker", "Stock ticker", ticker, "e.g. AAPL"),
    ], submit)
