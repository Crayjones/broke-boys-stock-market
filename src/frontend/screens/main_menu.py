from textual.app import ComposeResult
from textual.widgets import Static

from frontend.base import IBMScreen
from frontend.queries import holdings_value, money
from frontend.screens.saves import autosave_status

MENU = [
    ("1", "Work with clients", "WRKCLI"),
    ("2", "Work with portfolios", "WRKPF"),
    ("3", "Work with stocks", "WRKSTK"),
    ("4", "Work with transactions", "WRKTRN"),
    ("5", "Master portfolio overview", "WRKMST"),
    ("6", "Manage saved games", "WRKSAV"),
    ("7", "Save current game", "SAVGAM"),
    ("8", "Work with watchlist", "WRKWCH"),
]


class MainMenu(IBMScreen):
    SCREEN_ID = "MAIN"
    SCREEN_TITLE = "Broke Boys Stock Market"
    COMMAND_PROMPT = "Selection or command"
    FKEYS = "F5=Refresh   90=Sign off"

    def compose_body(self) -> ComposeResult:
        yield Static("Select one of the following:", classes="instructions")
        yield Static("")
        for number, text, command in MENU:
            yield Static("     {:>2}. {:<40}{}".format(number, text, command), classes="menuitem")
        yield Static("     90. Sign off", classes="menuitem")
        yield Static("")
        yield Static("", id="summary")

    def refresh_data(self) -> None:
        broker = self.broker
        portfolios = broker.master_portfolio.get_portfolios()
        cash = sum(p.cash for p in portfolios)
        values = [holdings_value(broker, p) for p in portfolios]
        invested = sum(values) if all(value is not None for value in values) else None
        self.query_one("#summary", Static).update(
            " Brokerage summary\n"
            "   Clients / portfolios  :  {} / {}\n"
            "   Cash on hand  . . . . :  {}\n"
            "   Managed value . . . . :  {}\n"
            "   Last auto-save  . . . :  {}".format(
                len(broker.get_clients()), len(portfolios), money(cash),
                money(cash + invested if invested is not None else None),
                autosave_status(broker))
        )

    def handle_input(self, text: str) -> bool:
        if text == "90":
            self.app.exit()
            return True
        for number, _, command in MENU:
            if text == number:
                self.run_command(command)
                return True
        if text.isdigit():
            self.error("Selection {} not valid.".format(text))
            return True
        return False
