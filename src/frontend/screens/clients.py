from textual.app import ComposeResult
from textual.widgets import Static

from frontend.base import EntryScreen, Field, WorkWithScreen
from frontend.queries import leader, money, portfolios_for_client, right, total_value


class ClientMenu(WorkWithScreen):
    """WRKCLI - Work with clients."""

    SCREEN_ID = "WRKCLI"
    SCREEN_TITLE = "Work with Clients"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Create client   F12=Cancel"
    OPTIONS = {"2": "Display", "5": "Portfolios", "8": "Transactions"}
    COLUMNS = [("id", "Client"), ("name", "Name"), ("email", "Email"),
               ("pfs", "Portfolios"), ("created", "Created")]

    def load_rows(self):
        for c in self.broker.get_clients():
            count = len(portfolios_for_client(self.broker, c.client_id))
            yield c.client_id, (c.client_id, c.name, c.email, right(count),
                                c.created.strftime("%m/%d/%y"))

    def run_option(self, option, key):
        command = {"2": "DSPCLI CLI({})", "5": "WRKPF CLI({})", "8": "WRKTRN CLI({})"}[option]
        self.run_command(command.format(key))

    def action_create(self):
        self.run_command("CRTCLI")


class ClientDetailsScreen(WorkWithScreen):
    """DSPCLI - a client and the portfolios they own."""

    SCREEN_ID = "DSPCLI"
    SCREEN_TITLE = "Display Client"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Create portfolio   F12=Cancel"
    OPTIONS = {"5": "Work with", "8": "Transactions"}
    COLUMNS = [("id", "Portfolio"), ("cash", "Cash"), ("total", "Total value"),
               ("count", "Holdings")]
    EMPTY_TEXT = "(No portfolios. Press F6 to create one.)"

    def __init__(self, client_id: str):
        super().__init__()
        self.client_id = client_id

    def compose_top(self) -> ComposeResult:
        yield Static("", id="details", classes="details")

    def refresh_data(self):
        c = self.broker.find_client(self.client_id)
        self.query_one("#details", Static).update("\n".join([
            leader("Client ID") + "  " + c.client_id,
            leader("Name") + "  " + c.name,
            leader("Email") + "  " + c.email,
            leader("Client since") + "  " + c.created.strftime("%m/%d/%y"),
        ]))
        super().refresh_data()

    def load_rows(self):
        for p in portfolios_for_client(self.broker, self.client_id):
            yield p.portfolio_id, (p.portfolio_id, right(money(p.cash)),
                                   right(money(total_value(self.broker, p))),
                                   right(len(p.holdings)))

    def run_option(self, option, key):
        command = {"5": "DSPPF PFL({})", "8": "WRKTRN PFL({})"}[option]
        self.run_command(command.format(key))

    def action_create(self):
        self.run_command("CRTPF CLI({})".format(self.client_id))


def create_client_form(broker) -> EntryScreen:
    def submit(values):
        client = broker.create_client(values["name"], values["email"])
        return "Client {} ({}) created.".format(client.client_id, client.name)

    return EntryScreen("CRTCLI", "Create Client", [
        Field("name", "Client name"),
        Field("email", "Email address"),
    ], submit)
