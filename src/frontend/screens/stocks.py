import asyncio

from rich.text import Text
from textual import work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Input, Label, Static

from frontend.base import FieldInput, IBMScreen, WorkWithScreen
from frontend.price_chart import PriceChart
from frontend.queries import format_table, leader, money, right, signed


class StockMenu(WorkWithScreen):
    """WRKSTK - market listing with search and paging."""

    SCREEN_ID = "WRKSTK"
    SCREEN_TITLE = "Work with Stocks"
    FKEYS = "F3=Main menu   F5=Refresh prices   F12=Cancel   PgUp/PgDn=Page"
    OPTIONS = {"2": "Display", "6": "Buy", "7": "Pay dividend", "8": "Add to watchlist"}
    REFRESH_SUCCESS = "Prices refreshed."
    COLUMNS = [("ticker", "Ticker"), ("name", "Company"),
               ("price", "Price"), ("change", "Change")]

    def __init__(self, search: str = ""):
        super().__init__()
        self.search = search

    def compose_top(self) -> ComposeResult:
        with Horizontal(classes="fieldrow"):
            yield Label(leader("Search ticker or company"), classes="label")
            yield FieldInput(self.search, id="search")

    def load_rows(self):
        term = self.search.upper()
        for s in sorted(self.broker.market.get_all_stocks(), key=lambda s: s.ticker):
            if term and term not in s.ticker.upper() and term not in s.name.upper():
                continue
            yield s.ticker, (s.ticker, s.name, right(money(s.price)),
                             signed(s.change, s.change_pct))

    def enter_pressed(self):
        search = self.query_one("#search", Input)
        if self.focused is search or search.value.strip().upper() != self.search.upper():
            self.search = search.value.strip()
            self.page = 0
            self.refresh_data()
            self.message("{} stock(s) match.".format(len(self.rows)) if self.search else "")
            if self.rows:
                self.query_one("#opt-0", Input).focus()
            return
        super().enter_pressed()

    def action_refresh_screen(self):
        self.app.refresh_stock_prices(self)

    def refresh_quotes(self):
        self.save_page_options()
        pending = self.pending.copy()
        self.refresh_data()
        self.pending = pending
        self.render_page()

    def run_option(self, option, key):
        if option == "8":
            try:
                self.broker.add_to_watchlist(key)
            except ValueError as exc:
                self.error(str(exc))
                return
            self.message("{} added to the watchlist.".format(key))
            return
        if option == "7":
            self.run_command("PAYDIV STK({})".format(key))
            return
        self.run_command(("DSPSTK STK({})" if option == "2" else "BUY STK({})").format(key))


def session_labels(count: int):
    """Labels for daily closes, oldest first: T-4 ... T-1, Latest."""
    return ["T-{}".format(count - 1 - i) if i < count - 1 else "Latest" for i in range(count)]


# Price timeframes (user story 17): code, name, calendar days to fetch.
# 1W and 1M use the closes the market already loads; 3M and 1Y are fetched.
TIMEFRAMES = [("1W", "1 week", 7), ("1M", "1 month", 31),
              ("3M", "3 months", 92), ("1Y", "1 year", 366)]
LOADED_TIMEFRAMES = ("1W", "1M")


def timeframe_name(code):
    for timeframe_code, name, days in TIMEFRAMES:
        if timeframe_code == code:
            return name
    return code


def timeframe_days(code):
    for timeframe_code, name, days in TIMEFRAMES:
        if timeframe_code == code:
            return days
    return 31


def next_timeframe(code):
    codes = [timeframe_code for timeframe_code, name, days in TIMEFRAMES]
    return codes[(codes.index(code) + 1) % len(codes)]


def timeframe_picker(code) -> str:
    """'1W [1M] 3M 1Y' with the chosen one in brackets."""
    parts = []
    for timeframe_code, name, days in TIMEFRAMES:
        parts.append("[" + timeframe_code + "]" if timeframe_code == code else timeframe_code)
    return " ".join(parts)


def date_labels(dates):
    labels = []
    for day in dates:
        labels.append(day.strftime("%m/%d") if day is not None else "")
    return labels


def draw_chart(screen, stock, heading_prefix="", timeframe="1M", fetched=None) -> list:
    """Fill a screen's #price-chart, #chart-heading and #range. Uses the backend's
    price_History (daily closes, oldest first) for 1W and 1M, or `fetched`
    (dates, closes) for longer timeframes. Returns the closes plotted."""
    if fetched is not None:
        dates, closes = fetched
        history = []
        days = []
        for day, price in zip(dates, closes):
            if price is not None:
                history.append(price)
                days.append(day)
        labels = date_labels(days)
        if not any(labels):
            labels = session_labels(len(history))
    else:
        history = [price for price in stock.history if price is not None]
        if timeframe == "1W":
            history = history[-5:]  # about one week of trading days
        labels = session_labels(len(history))

    screen.query_one("#price-chart", PriceChart).set_data(history, labels, stock.prev_close)
    sessions = "{} session{}".format(len(history), "" if len(history) == 1 else "s")
    screen.query_one("#chart-heading", Static).update(heading_prefix + (
        "{}  Daily closes, {} ({})".format(timeframe_picker(timeframe), timeframe_name(timeframe),
                                           sessions)
        if history else "{}  Daily closes".format(timeframe_picker(timeframe))))
    if history:
        legend = "  Period low {}   high {}".format(money(min(history)), money(max(history)))
        if stock.prev_close is not None:
            legend += "   ╌╌ previous close"
    else:
        legend = "  No price history from the market yet. Press F5 to refresh."
    screen.query_one("#range", Static).update(legend)
    return history


class StockDetailsScreen(IBMScreen):
    """DSPSTK - one stock's quote and its price history, all from the backend."""

    SCREEN_ID = "DSPSTK"
    SCREEN_TITLE = "Display Stock"
    FKEYS = "F3=Main menu  F5=Refresh  F6=Buy  F7=Sell  F10=Full chart  F12=Cancel"
    REFRESH_SUCCESS = "Quote refreshed."
    RECENT_ROWS = 7

    BINDINGS = [
        Binding("f6", "trade('BUY')", show=False, priority=True),
        Binding("f7", "trade('SELL')", show=False, priority=True),
        Binding("f8", "next_timeframe", show=False, priority=True),
        Binding("f10", "full_chart", show=False, priority=True),
    ]

    def __init__(self, ticker: str):
        super().__init__()
        self.ticker = ticker
        self.timeframe = "1M"
        self.fetched = {}  # timeframe code -> (dates, closes) fetched from the market

    def compose_body(self) -> ComposeResult:
        # Quote on the left, recent closes on the right, chart across the bottom.
        with Horizontal(id="quote"):
            yield Static("", id="details", classes="details")
            with Vertical(id="recent"):
                yield Static("", id="history-header", classes="sfl-header")
                yield Static("", id="history")
        yield Static("", id="chart-heading", classes="instructions")
        yield PriceChart(id="price-chart")
        yield Static("", id="range", classes="legend")

    def refresh_data(self):
        s = self.broker.market.get_stock(self.ticker)
        details = self.query_one("#details", Static)
        company = Text(s.name)
        company.truncate(max(8, self.app.display_size[0] - 58), overflow="ellipsis")
        details.tooltip = s.name
        # signed() colors the change green or red, so keep it as Text (not .plain).
        lines = []
        for label, value in [
            ("Ticker", s.ticker), ("Company", company.plain),
            ("Last price", money(s.price)), ("Change", signed(s.change, s.change_pct)),
            ("Bid / Ask", "{} / {}".format(money(s.bid), money(s.ask))),
            ("Day range", "{} - {}".format(money(s.day_low), money(s.day_high))),
            ("Previous close", money(s.prev_close)),
        ]:
            lines.append(Text.assemble(leader(label, 20) + "  ", value))
        details.update(Text("\n").join(lines))

        draw_chart(self, s, "F8=Timeframe: ", self.timeframe, self.fetched.get(self.timeframe))
        # The recent closes on the right always come from the last month.
        history = [price for price in s.history if price is not None]
        labels = session_labels(len(history))
        rows = [(label, right(money(price)))
                for label, price in reversed(list(zip(labels, history))[-self.RECENT_ROWS:])]
        header, lines = format_table([("session", "Session"), ("close", "Close")], rows)
        self.query_one("#history-header", Static).update(header)
        self.query_one("#history", Static).update(Text("\n").join(lines))

    def action_refresh_screen(self):
        self.app.refresh_stock_prices(self)

    def refresh_quotes(self):
        self.refresh_data()

    def display_changed(self):
        self.refresh_data()

    def action_trade(self, action):
        self.run_command("{} STK({})".format(action, self.ticker))

    def action_full_chart(self):
        self.app.push_screen(StockChartScreen(self.ticker, self.timeframe,
                                              self.fetched.get(self.timeframe)))

    def action_next_timeframe(self):
        """F8: 1W -> 1M -> 3M -> 1Y -> 1W ..."""
        self.timeframe = next_timeframe(self.timeframe)
        if self.timeframe in LOADED_TIMEFRAMES or self.timeframe in self.fetched:
            self.refresh_data()
            self.message("Showing {}.".format(timeframe_name(self.timeframe)))
            return
        self.message("Loading {} of prices...".format(timeframe_name(self.timeframe)))
        self.fetch_timeframe(self.timeframe)

    @work(group="timeframe", exclusive=True, exit_on_error=False)
    async def fetch_timeframe(self, code):
        """Get a longer price history from the market without freezing the screen."""
        try:
            data = await asyncio.to_thread(self.broker.market.get_price_history,
                                           self.ticker, timeframe_days(code))
        except Exception as exc:
            self.error("Unable to load {}: {}".format(timeframe_name(code), exc))
            return
        self.fetched[code] = data
        if self.timeframe == code and self.is_attached:
            self.refresh_data()
            self.message("Showing {}.".format(timeframe_name(code)))

    def on_click(self, event):
        # The chart is read-only; clicks leave the command field and cursor alone.
        chart = self.query_one("#price-chart", PriceChart)
        if chart.region.contains(event.screen_x, event.screen_y):
            self.set_initial_focus()
            event.stop()
            return
        super().on_click(event)


class StockChartScreen(IBMScreen):
    """F10 from DSPSTK: the price chart alone, filling the whole terminal."""

    SCREEN_ID = "DSPSTK"
    FULL_SCREEN = True
    FKEYS = "F3=Main menu   F5=Refresh   F10=Small screen   F12=Cancel"
    REFRESH_SUCCESS = "Chart refreshed."

    BINDINGS = [Binding("f10", "cancel", show=False, priority=True)]

    def __init__(self, ticker: str, timeframe: str = "1M", fetched=None):
        self.SCREEN_TITLE = "Price Chart - " + ticker
        super().__init__()
        self.ticker = ticker
        self.timeframe = timeframe
        self.fetched = fetched

    def compose_body(self) -> ComposeResult:
        yield Static("", id="chart-heading", classes="instructions")
        yield PriceChart(id="price-chart", classes="full")
        yield Static("", id="range", classes="legend")

    def refresh_data(self):
        s = self.broker.market.get_stock(self.ticker)
        # Keep the change colored (green up, red down) in the heading too.
        heading = Text.assemble(
            "{} {}   Last {}   Change ".format(s.ticker, s.name, money(s.price)),
            signed(s.change, s.change_pct), "   ·   ")
        draw_chart(self, s, heading, timeframe=self.timeframe, fetched=self.fetched)

    def action_refresh_screen(self):
        self.app.refresh_stock_prices(self)

    def refresh_quotes(self):
        self.refresh_data()

    def on_click(self, event):
        chart = self.query_one("#price-chart", PriceChart)
        if chart.region.contains(event.screen_x, event.screen_y):
            self.set_initial_focus()
            event.stop()
            return
        super().on_click(event)
