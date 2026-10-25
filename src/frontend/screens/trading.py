from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Input, Label, Static

from frontend.base import FieldInput, IBMScreen
from frontend.queries import client_name, leader, money

FIELDS = [
    ("action", "Action", "BUY, SELL"),
    ("portfolio", "Portfolio ID", "e.g. P001"),
    ("ticker", "Ticker symbol", "e.g. AAPL"),
    ("shares", "Number of shares", "whole shares"),
]


class FieldError(ValueError):
    def __init__(self, field: str, text: str):
        super().__init__(text)
        self.field = field


class TradingScreen(IBMScreen):
    """BUY / SELL - shared trade entry with a preview-then-confirm step.

    Can be opened blank, with a portfolio preselected (from WRKPF/DSPPF),
    or with a ticker preselected (from WRKSTK/DSPSTK).
    """

    SCREEN_ID = "TRADE"
    SCREEN_TITLE = "Buy or Sell Stock"
    FKEYS = "F3=Main menu   F5=Reset   F12=Cancel"

    def __init__(self, action="BUY", portfolio_id="", ticker="", shares=""):
        super().__init__()
        self.initial = {"action": action, "portfolio": portfolio_id,
                        "ticker": ticker, "shares": shares}
        self.previewed = None

    def compose_body(self) -> ComposeResult:
        yield Static("Type choices, press Enter to preview. Press Enter again to confirm.",
                     classes="instructions")
        yield Static("")
        for key, label, hint in FIELDS:
            with Horizontal(classes="fieldrow"):
                yield Label(leader(label), classes="label")
                yield FieldInput(self.initial[key], id="f-" + key)
                yield Static("  " + hint, id="hint-" + key, classes="hint")
        yield Static("")
        yield Static("", id="preview", classes="details")

    def set_initial_focus(self) -> None:
        for key, _, _ in FIELDS:
            if not self.initial[key]:
                self.query_one("#f-" + key, Input).focus()
                return
        self.query_one("#f-shares", Input).focus()

    def values(self):
        return {key: self.query_one("#f-" + key, Input).value.strip().upper()
                for key, _, _ in FIELDS}

    def on_input_changed(self, event: Input.Changed) -> None:
        # Any edit after a preview means the user has to preview again.
        if not (event.input.id and event.input.id.startswith("f-") and self.previewed):
            return
        v = self.values()
        if (v["action"], v["portfolio"], v["ticker"], v["shares"]) != self.previewed_text:
            self.previewed = None
            self.query_one("#preview", Static).update("")

    # --- validation and preview -----------------------------------------
    def validate(self, v):
        if v["action"] not in ("BUY", "SELL"):
            raise FieldError("action", "Action must be BUY or SELL.")
        portfolio = self.broker.master_portfolio.find_portfolio(v["portfolio"]) if v["portfolio"] else None
        if not portfolio:
            raise FieldError("portfolio", "Portfolio '{}' not found.".format(v["portfolio"]))
        stock = self.broker.market.get_stock(v["ticker"]) if v["ticker"] else None
        if not stock:
            raise FieldError("ticker", "Stock '{}' not found.".format(v["ticker"]))
        if stock.price is None or stock.price <= 0:
            raise FieldError("ticker", "Price not available yet. Refresh the stock quote and try again.")
        if not v["shares"].isdigit() or int(v["shares"]) <= 0:
            raise FieldError("shares", "Shares must be a whole number greater than zero.")
        shares = int(v["shares"])
        held = portfolio.holdings.get(stock.ticker, 0)
        if v["action"] == "BUY" and shares * stock.price > portfolio.cash:
            raise FieldError("shares", "Insufficient cash: {} costs {}, {} available.".format(
                shares, money(shares * stock.price), money(portfolio.cash)))
        if v["action"] == "SELL" and shares > held:
            raise FieldError("shares", "Portfolio {} holds only {} shares of {}.".format(
                portfolio.portfolio_id, held, stock.ticker))
        return portfolio, stock, shares

    def show_preview(self, action, portfolio, stock, shares):
        amount = shares * stock.price
        held = portfolio.holdings.get(stock.ticker, 0)
        owner = client_name(self.broker, portfolio.client_id)
        lines = [
            " Trade preview",
            "   " + leader("Portfolio", 28) + "  {} ({})".format(portfolio.portfolio_id, owner),
            "   " + leader("Stock", 28) + "  {} {}".format(stock.ticker, stock.name),
            "   " + leader("Price per share", 28) + "  " + money(stock.price),
        ]
        if action == "BUY":
            lines += [
                "   " + leader("Total cost", 28) + "  " + money(amount),
                "   " + leader("Cash after trade", 28) + "  " + money(portfolio.cash - amount),
                "   " + leader("Shares after trade", 28) + "  {}".format(held + shares),
            ]
        else:
            lines += [
                "   " + leader("Sale proceeds", 28) + "  " + money(amount),
                "   " + leader("Cash after trade", 28) + "  " + money(portfolio.cash + amount),
                "   " + leader("Shares after trade", 28) + "  {}".format(held - shares),
            ]
        self.query_one("#preview", Static).update("\n".join(lines))

    # --- Enter: preview, then confirm -----------------------------------
    def enter_pressed(self) -> None:
        v = self.values()
        try:
            portfolio, stock, shares = self.validate(v)
        except FieldError as exc:
            self.previewed = None
            self.query_one("#preview", Static).update("")
            self.query_one("#f-" + exc.field, Input).focus()
            self.error(str(exc))
            return

        key = (v["action"], portfolio.portfolio_id, stock.ticker, shares, stock.price)
        if self.previewed != key:
            old_price = self.previewed_price_for(key)
            self.show_preview(v["action"], portfolio, stock, shares)
            self.previewed = key
            self.previewed_text = (v["action"], v["portfolio"], v["ticker"], v["shares"])
            if old_price is not None:
                # Same trade, but the price moved since the preview: never trade at a
                # price that wasn't on screen.
                self.price_moved_message(stock.ticker, old_price, stock.price)
            else:
                self.message("Press Enter to confirm {} of {} {}, or F12 to cancel.".format(
                    "purchase" if v["action"] == "BUY" else "sale", shares, stock.ticker))
            return

        trade = self.broker.buy if v["action"] == "BUY" else self.broker.sell
        try:
            transaction = trade(portfolio.portfolio_id, stock.ticker, shares)
        except Exception as exc:
            self.previewed = None
            self.error("Trade rejected: {}".format(exc))
            return
        self.previewed = None
        self.query_one("#f-shares", Input).value = ""
        self.query_one("#f-shares", Input).focus()
        self.query_one("#preview", Static).update("")
        self.message("{} {} shares of {} at {} for portfolio {} completed.".format(
            "Bought" if v["action"] == "BUY" else "Sold", shares, stock.ticker,
            money(transaction.price), portfolio.portfolio_id))

    def previewed_price_for(self, key):
        """The previewed price if `key` is the previewed trade at a different price."""
        if self.previewed and self.previewed[:4] == key[:4] and self.previewed[4] != key[4]:
            return self.previewed[4]
        return None

    def price_moved_message(self, ticker, old_price, new_price):
        self.message("{} price moved from {} to {}. Preview updated; press Enter to confirm "
                     "at the new price.".format(ticker, money(old_price), money(new_price)))

    def refresh_quotes(self) -> None:
        """Backend prices changed (the app's 2-second check): keep an open preview current."""
        if not self.previewed:
            return
        v = self.values()
        try:
            portfolio, stock, shares = self.validate(v)
        except FieldError as exc:
            # e.g. the price rose and the cash no longer covers the purchase
            self.previewed = None
            self.query_one("#preview", Static).update("")
            self.error(str(exc))
            return
        key = (v["action"], portfolio.portfolio_id, stock.ticker, shares, stock.price)
        old_price = self.previewed_price_for(key)
        if old_price is not None:
            self.show_preview(v["action"], portfolio, stock, shares)
            self.previewed = key
            self.price_moved_message(stock.ticker, old_price, stock.price)

    def action_refresh_screen(self) -> None:
        for key, _, _ in FIELDS:
            self.query_one("#f-" + key, Input).value = self.initial[key]
        self.previewed = None
        self.query_one("#preview", Static).update("")
        self.message("Fields reset.")
