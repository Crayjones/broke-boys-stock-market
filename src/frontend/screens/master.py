from textual.app import ComposeResult
from textual.widgets import Static

from frontend.base import WorkWithScreen
from frontend.queries import aggregate_holdings, holdings_value, leader, money, price_of, right


class MasterPortfolioScreen(WorkWithScreen):
    """WRKMST - brokerage-wide totals and every position across all portfolios."""

    SCREEN_ID = "WRKMST"
    SCREEN_TITLE = "Master Portfolio Overview"
    OPTIONS = {"2": "Stock details", "8": "Transactions"}
    COLUMNS = [("ticker", "Ticker"), ("name", "Company"), ("shares", "Total shares"),
               ("holders", "Portfolios"), ("price", "Price"), ("value", "Market value"),
               ("pct", "% Invested")]
    WIDE_COLUMNS = frozenset({"holders"})

    def compose_top(self) -> ComposeResult:
        yield Static("", id="details", classes="details")

    def refresh_data(self):
        broker = self.broker
        portfolios = broker.master_portfolio.get_portfolios()
        cash = sum(p.cash for p in portfolios)
        values = [holdings_value(broker, p) for p in portfolios]
        self.invested = sum(values) if all(value is not None for value in values) else None
        self.query_one("#details", Static).update("\n".join([
            leader("Clients") + "  {}".format(len(broker.get_clients())),
            leader("Portfolios") + "  {}".format(len(portfolios)),
            leader("Combined cash") + "  " + money(cash),
            leader("Invested (market value)") + "  " + money(self.invested),
            leader("Total managed value") + "  " + money(
                cash + self.invested if self.invested is not None else None),
        ]))
        super().refresh_data()

    def load_rows(self):
        totals = aggregate_holdings(self.broker)
        rows = []
        for ticker, entry in totals.items():
            stock = self.broker.market.get_stock(ticker)
            price = price_of(self.broker, ticker)
            value = entry["shares"] * price if price is not None else None
            rows.append((value if value is not None else -1, ticker, (
                ticker, stock.name if stock else "?", right(entry["shares"]),
                right(entry["holders"]), right(money(price)),
                right(money(value)),
                right("{:.1f}%".format(value / self.invested * 100 if self.invested else 0)
                      if value is not None and self.invested is not None else "N/A"))))
        for _, ticker, cells in sorted(rows, reverse=True):
            yield ticker, cells

    def run_option(self, option, key):
        self.run_command(("DSPSTK STK({})" if option == "2" else "WRKTRN STK({})").format(key))
