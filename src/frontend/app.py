import asyncio

from textual import work
from textual.app import App

from frontend.base import IBMScreen
from frontend.commands import CommandProcessor
from frontend.screens.main_menu import MainMenu
from frontend.screens.stocks import StockChartScreen, StockDetailsScreen, StockMenu
from frontend.screens.trading import TradingScreen


# DDS DSPSIZ values: (columns, rows, description)
DISPLAY_SIZES = {
    "*DS3": (80, 24, "24 x 80 (3179-2)"),
    "*DS4": (132, 27, "27 x 132 (3477-FC)"),
}

# How often to re-read the backend's Stock objects (no API calls) and redraw changes.
QUOTE_CHECK_SECONDS = 2


class StockApp(App):
    """Broke Boys Stock Market - IBM i style terminal frontend."""

    CSS_PATH = "ibm.tcss"
    TITLE = "Broke Boys Stock Market"
    ENABLE_COMMAND_PALETTE = False

    def __init__(self, broker, display: str = "*DS3"):
        super().__init__()
        self.broker = broker
        self.display_mode = display
        self.command_processor = CommandProcessor(self)
        self._price_refresh_worker = None
        self._price_refresh_targets = []
        self._quote_signature = None

    def refresh_stock_prices(self, screen) -> None:
        """Redraw cached prices now and share one background fetch across screens."""
        screen.refresh_quotes()
        if not hasattr(self.broker.market, "refresh_prices"):
            screen.message(screen.REFRESH_SUCCESS)
            return
        screen.message("Refreshing prices in background. You can keep working.")
        if screen not in self._price_refresh_targets:
            self._price_refresh_targets.append(screen)
        if self._price_refresh_worker is None or self._price_refresh_worker.is_finished:
            self._price_refresh_worker = self._fetch_stock_prices()

    @work(group="stock-prices", exit_on_error=False)
    async def _fetch_stock_prices(self) -> None:
        problem = None
        try:
            await asyncio.to_thread(self.broker.market.refresh_prices)
        except Exception as exc:
            problem = str(exc)

        targets = self._price_refresh_targets
        self._price_refresh_targets = []
        self._quote_signature = None
        for screen in self.screen_stack:
            # The worker belongs to the app, so F12 can close a requesting screen.
            if screen.is_mounted and isinstance(screen, (StockMenu, StockDetailsScreen, StockChartScreen)):
                if problem is not None:
                    if screen in targets:
                        screen.error("Unable to refresh prices: {}".format(problem))
                else:
                    screen.refresh_quotes()
                    if screen in targets:
                        screen.message(screen.REFRESH_SUCCESS)

    @property
    def display_size(self):
        columns, rows, _ = DISPLAY_SIZES[self.display_mode]
        return columns, rows

    @property
    def wide(self) -> bool:
        return self.display_mode == "*DS4"

    def set_display(self, mode: str) -> None:
        """Switch every open screen between 24x80 and 27x132."""
        self.display_mode = mode
        for screen in self.screen_stack:
            if isinstance(screen, IBMScreen) and screen.is_mounted:
                screen.apply_display()

    def on_mount(self) -> None:
        self.push_screen(MainMenu())
        self._quote_signature = self.quote_signature()
        self.set_interval(QUOTE_CHECK_SECONDS, self.redraw_changed_quotes)

    def quote_signature(self):
        """Everything a stock screen shows, read from the backend's cached Stock objects."""
        return tuple((s.ticker, s.price, s.bid, s.ask, s.day_low, s.day_high, tuple(s.history))
                     for s in self.broker.market.get_all_stocks())

    def redraw_changed_quotes(self) -> None:
        """The backend updates prices on its own thread; redraw stock screens and any
        open trade preview when they change."""
        signature = self.quote_signature()
        if signature == self._quote_signature:
            return
        self._quote_signature = signature
        for screen in self.screen_stack:
            if screen.is_mounted and isinstance(
                    screen, (StockMenu, StockDetailsScreen, StockChartScreen, TradingScreen)):
                screen.refresh_quotes()

    def go_main(self) -> None:
        """MAIN command: unwind the screen stack back to the main menu."""
        while not isinstance(self.screen, MainMenu) and len(self.screen_stack) > 2:
            self.pop_screen()
