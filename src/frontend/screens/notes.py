"""Portfolio notes (user story 22): WRKNOTE lists a portfolio's notes so the
broker can keep track of strategies or deadlines. ADDNOTE adds one."""

from textual.app import ComposeResult
from textual.widgets import Static

from frontend.base import EntryScreen, Field, WorkWithScreen
from frontend.queries import client_name, leader


class NotesScreen(WorkWithScreen):
    """WRKNOTE - Work with portfolio notes."""

    SCREEN_ID = "WRKNOTE"
    SCREEN_TITLE = "Work with Portfolio Notes"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Add note   F12=Cancel"
    OPTIONS = {"4": "Remove"}
    COLUMNS = [("number", "No."), ("note", "Note")]
    EMPTY_TEXT = "(No notes yet. Press F6 to add one.)"

    def __init__(self, portfolio_id: str):
        super().__init__()
        self.portfolio_id = portfolio_id

    def compose_top(self) -> ComposeResult:
        yield Static("", id="details", classes="details")

    def refresh_data(self):
        p = self.broker.master_portfolio.find_portfolio(self.portfolio_id)
        if p is None:
            self.query_one("#details", Static).update(
                "Portfolio {} no longer exists.".format(self.portfolio_id))
        else:
            self.query_one("#details", Static).update(
                leader("Portfolio") + "  {}   Owner: {} {}".format(
                    p.portfolio_id, p.client_id, client_name(self.broker, p.client_id)))
        super().refresh_data()

    def load_rows(self):
        p = self.broker.master_portfolio.find_portfolio(self.portfolio_id)
        if p is None:
            return
        number = 1
        for note in p.notes:
            # The row key is the note's position in the list, starting at 0.
            yield str(number - 1), (str(number), note)
            number += 1

    def run_option(self, option, key):
        try:
            self.broker.remove_note(self.portfolio_id, int(key))
        except ValueError as exc:
            self.error(str(exc))
            return
        self.refresh_with_message("Note {} removed.".format(int(key) + 1))

    def refresh_with_message(self, text):
        self.refresh_data()
        self.message(text)

    def action_create(self):
        self.run_command("ADDNOTE PFL({})".format(self.portfolio_id))


def add_note_form(broker, portfolio_id: str = "") -> EntryScreen:
    """ADDNOTE - add a dated note to a portfolio."""

    def submit(values):
        portfolio_id = values["portfolio"].strip().upper()
        broker.add_note(portfolio_id, values["note"])
        return "Note added to {}.".format(portfolio_id)

    return EntryScreen("ADDNOTE", "Add Portfolio Note", [
        Field("portfolio", "Portfolio ID", portfolio_id, "e.g. P001"),
        Field("note", "Note", "", "strategy, deadline..."),
    ], submit)
