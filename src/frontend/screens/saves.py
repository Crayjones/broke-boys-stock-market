"""Saved games: WRKSAV (manage saves), SAVGAM (save now), the confirm screen
used before a save is loaded, overwritten or deleted, and DSPRVL, which shows
every portfolio revalued at today's prices after a game is loaded."""

from datetime import datetime

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.widgets import Static

from frontend.base import EntryScreen, Field, IBMScreen, WorkWithScreen
from frontend.queries import client_name, leader, money, right, signed, total_value

AUTOSAVE_NOTE = "On - after every change and at sign off"


def when(moment) -> str:
    return moment.strftime("%m/%d/%y  %H:%M:%S") if moment else "N/A"


def autosave_status(broker) -> str:
    if broker.autosave_error:
        return "FAILED: " + broker.autosave_error
    if broker.last_autosave:
        return when(broker.last_autosave)
    return "Not yet this session"


class ConfirmScreen(IBMScreen):
    """IBM i style 'Confirm' display: Enter confirms, F12 returns unchanged."""

    FKEYS = "F12=Cancel"

    def __init__(self, screen_id: str, title: str, lines):
        self.SCREEN_ID = screen_id
        self.SCREEN_TITLE = title
        self.lines = lines
        super().__init__()

    def compose_body(self) -> ComposeResult:
        yield Static("Press Enter to confirm your choice. Press F12=Cancel to return "
                     "and change your choice.", classes="instructions")
        yield Static("\n".join(self.lines), classes="details")

    def enter_pressed(self) -> None:
        self.dismiss(True)


class SaveMenu(WorkWithScreen):
    """WRKSAV - Work with saved games."""

    SCREEN_ID = "WRKSAV"
    SCREEN_TITLE = "Work with Saved Games"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Save current game   F10=Last load   F12=Cancel"
    OPTIONS = {"1": "Load", "2": "Overwrite with current game", "4": "Delete"}
    COLUMNS = [("save", "Save"), ("type", "Type"), ("saved", "Saved"),
               ("clients", "Clients"), ("pfs", "Pfls"), ("value", "Value at save"),
               ("description", "Description")]
    EMPTY_TEXT = "(No saved games. Press F6 to save the current game.)"

    BINDINGS = [Binding("f10", "last_load", show=False, priority=True)]

    def compose_top(self) -> ComposeResult:
        yield Static("", id="details", classes="details")

    def refresh_data(self):
        broker = self.broker
        self.saves = {info.get_name(): info for info in broker.list_saves()}
        self.query_one("#details", Static).update("\n".join([
            leader("Auto-save") + "  " + AUTOSAVE_NOTE,
            leader("Last auto-save") + "  " + autosave_status(broker),
            leader("Current game loaded from") + "  " + (broker.loaded_from or "(new game)"),
        ]))
        super().refresh_data()

    def load_rows(self):
        for name, info in self.saves.items():
            if info.get_problem():
                yield name, (name, "*ERROR", info.get_saved_at().strftime("%m/%d/%y %H:%M"),
                             right("-"), right("-"), right("-"),
                             "Can't load: " + info.get_problem())
                continue
            yield name, (name, "*AUTO" if info.is_auto() else "*USER",
                         info.get_saved_at().strftime("%m/%d/%y %H:%M"),
                         right(info.get_client_count()), right(info.get_portfolio_count()),
                         right(money(info.get_value())), info.get_description())

    def run_option(self, option, key):
        info = self.saves.get(key)
        if info is None:
            self.error("Save {} no longer exists. Press F5 to refresh.".format(key))
            return
        if option == "1":
            self.confirm_load(info)
        elif option == "2":
            self.confirm_overwrite(info)
        else:
            self.confirm_delete(info)

    def summary_lines(self, info):
        return [
            leader("Save") + "  " + info.get_name(),
            leader("Saved") + "  " + when(info.get_saved_at()),
            leader("Clients / portfolios") + "  {} / {}".format(
                info.get_client_count(), info.get_portfolio_count()),
            leader("Value at save") + "  " + money(info.get_value()),
        ]

    def confirm_load(self, info):
        if info.get_problem():
            self.error("Save {} can't be loaded: {}".format(info.get_name(), info.get_problem()))
            return
        lines = self.summary_lines(info) + [
            "",
            "The current game is replaced by this save. Its portfolios are revalued",
            "at today's prices, and auto-save continues from the loaded game.",
            "Press F12, then F6, first if you want to keep the current game.",
        ]

        def load(ok):
            if ok:
                self.app.load_game(info.get_name(), self)

        self.app.push_screen(ConfirmScreen("WRKSAV", "Confirm Load of Saved Game", lines),
                             callback=load)

    def confirm_overwrite(self, info):
        if info.is_auto():
            self.error("{} is updated automatically. Press F6 to save under a new name."
                       .format(info.get_name()))
            return
        lines = self.summary_lines(info) + [
            "",
            "This save is replaced by the current game.",
        ]

        def overwrite(ok):
            if not ok:
                return
            try:
                saved = self.broker.save_game(info.get_name(), info.get_description(),
                                              overwrite=True)
            except Exception as exc:
                self.error("Save failed: {}".format(exc))
                return
            self.refresh_data()
            self.message("Current game saved over {} ({}).".format(
                saved.get_name(), money(saved.get_value())))

        self.app.push_screen(ConfirmScreen("WRKSAV", "Confirm Overwrite of Saved Game", lines),
                             callback=overwrite)

    def confirm_delete(self, info):
        lines = self.summary_lines(info) if not info.get_problem() else [
            leader("Save") + "  " + info.get_name(),
            leader("Problem") + "  " + info.get_problem(),
        ]
        if info.is_auto():
            lines += ["", "Auto-save will create it again at the next change or sign off."]

        def delete(ok):
            if not ok:
                return
            try:
                self.broker.delete_save(info.get_name())
            except Exception as exc:
                self.error(str(exc))
                return
            self.refresh_data()
            self.message("Save {} deleted.".format(info.get_name()))

        self.app.push_screen(ConfirmScreen("WRKSAV", "Confirm Delete of Saved Game", lines),
                             callback=delete)

    def action_create(self):
        self.run_command("SAVGAM")

    def action_last_load(self):
        report = self.broker.last_load
        if report is None:
            self.error("No saved game has been loaded this session.")
            return
        self.app.push_screen(RevaluationScreen(report, prices_as_of=self.app.prices_as_of))


def next_save_name(broker) -> str:
    taken = {info.get_name() for info in broker.list_saves()}
    number = 1
    while "SAVE{:02d}".format(number) in taken:
        number += 1
    return "SAVE{:02d}".format(number)


def save_game_form(broker, name: str = "") -> EntryScreen:
    """SAVGAM - save the current game under a new name (auto-save keeps running)."""

    def submit(values):
        saved = broker.save_game(values["name"], values["description"])
        return "Game saved as {} ({} portfolio(s), {}). Auto-save is still on.".format(
            saved.get_name(), saved.get_portfolio_count(), money(saved.get_value()))

    return EntryScreen("SAVGAM", "Save Current Game", [
        Field("name", "Save name", name or next_save_name(broker), "letters, digits, - _"),
        Field("description", "Description", "", "optional"),
    ], submit)


class RevaluationScreen(WorkWithScreen):
    """DSPRVL - a loaded game's portfolios: value when saved vs. at today's prices."""

    SCREEN_ID = "DSPRVL"
    SCREEN_TITLE = "Portfolios Updated to Current Prices"
    FKEYS = "Enter=Continue   F3=Main menu   F5=Refresh   F12=Cancel"
    OPTIONS = {"5": "Work with portfolio"}
    COLUMNS = [("id", "Portfolio"), ("owner", "Owner"), ("saved", "Value at save"),
               ("now", "Value now"), ("change", "Change")]
    EMPTY_TEXT = "(The saved game has no portfolios.)"

    def __init__(self, report, problem=None, prices_as_of=None):
        super().__init__()
        self.report = report
        self.problem = problem
        self.prices_as_of = prices_as_of

    def compose_top(self) -> ComposeResult:
        yield Static("", id="details", classes="details")

    def on_mount(self) -> None:
        super().on_mount()
        if self.problem:
            self.error("Prices could not be refreshed ({}). Values update when they arrive."
                       .format(self.problem))

    def refresh_data(self):
        portfolios = self.broker.master_portfolio.get_portfolios()
        saved_total = self.report.get_saved_total()
        values = [total_value(self.broker, p) for p in portfolios]
        now_total = sum(values) if all(v is not None for v in values) else None
        change = now_total - saved_total if now_total is not None else None
        pct = change / saved_total * 100 if change is not None and saved_total else None
        self.query_one("#details", Static).update(
            self.details_text(saved_total, now_total, change, pct))
        super().refresh_data()

    def details_text(self, saved_total, now_total, change, pct) -> Text:
        text = Text("\n".join([
            leader("Game loaded") + "  {}, saved {}".format(
                self.report.get_name(), when(self.report.get_saved_at())),
            leader("Prices as of") + "  " + (when(self.prices_as_of) if self.prices_as_of
                                            else "waiting for market data"),
            leader("Value at save") + "  " + money(saved_total),
            leader("Value at current prices") + "  " + money(now_total),
            leader("Change since save") + "  ",
        ]))
        change_text = signed(change, pct)
        change_text.justify = None
        text.append_text(change_text)
        return text

    def load_rows(self):
        for p in self.broker.master_portfolio.get_portfolios():
            saved = self.report.get_saved_value(p.portfolio_id)
            now = total_value(self.broker, p)
            change = now - saved if now is not None and saved is not None else None
            pct = change / saved * 100 if change is not None and saved else None
            yield p.portfolio_id, (p.portfolio_id, client_name(self.broker, p.client_id),
                                   right(money(saved)), right(money(now)), signed(change, pct))

    def refresh_quotes(self):
        """Prices arrived or moved (the app's 2-second check): redraw the values."""
        if self.prices_as_of is None and all(
                total_value(self.broker, p) is not None
                for p in self.broker.master_portfolio.get_portfolios()):
            # The load-time refresh failed, but the market's own updates caught up.
            self.prices_as_of = self.app.prices_as_of = datetime.now()
            self.broker.revalue_portfolios()
            self.message("Current prices arrived; portfolios updated.")
        self.save_page_options()
        pending = self.pending.copy()
        self.refresh_data()
        self.pending = pending
        self.render_page()

    def enter_pressed(self):
        self.save_page_options()
        if not self.pending:
            self.action_cancel()  # Enter = continue
            return
        super().enter_pressed()

    def run_option(self, option, key):
        self.run_command("DSPPF PFL({})".format(key))
