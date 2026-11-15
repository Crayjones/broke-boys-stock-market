from textual.app import ComposeResult
from textual.widgets import Static

from frontend.base import ConfirmScreen, EntryScreen, Field, WorkWithScreen
from frontend.queries import leader, money, portfolios_for_client, right, total_value
from frontend.screens.portfolios import confirm_delete_portfolio


class ClientMenu(WorkWithScreen):
    """WRKCLI - Work with clients."""

    SCREEN_ID = "WRKCLI"
    SCREEN_TITLE = "Work with Clients"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Create client   F12=Cancel"
    OPTIONS = {"2": "Display", "4": "Delete", "5": "Portfolios", "8": "Transactions"}
    COLUMNS = [("id", "Client"), ("name", "Name"), ("email", "Email"),
               ("pfs", "Portfolios"), ("created", "Created")]

    def load_rows(self):
        for c in self.broker.get_clients():
            count = len(portfolios_for_client(self.broker, c.client_id))
            yield c.client_id, (c.client_id, c.name, c.email, right(count),
                                c.created.strftime("%m/%d/%y"))

    def run_option(self, option, key):
        if option == "4":
            confirm_delete_client(self, key, self.refresh_with_message)
            return
        command = {"2": "DSPCLI CLI({})", "5": "WRKPF CLI({})", "8": "WRKTRN CLI({})"}[option]
        self.run_command(command.format(key))

    def action_create(self):
        self.run_command("CRTCLI")


class ClientDetailsScreen(WorkWithScreen):
    """DSPCLI - a client and the portfolios they own."""

    SCREEN_ID = "DSPCLI"
    SCREEN_TITLE = "Display Client"
    FKEYS = "F3=Main menu   F5=Refresh   F6=Create portfolio   F12=Cancel"
    OPTIONS = {"4": "Delete", "5": "Work with", "8": "Transactions"}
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
        if c is None:  # deleted from another screen
            self.query_one("#details", Static).update(
                "Client {} has been deleted. Press F12 to go back.".format(self.client_id))
            self.EMPTY_TEXT = ""
            super().refresh_data()
            return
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
        if option == "4":
            confirm_delete_portfolio(self, key, self.refresh_with_message)
            return
        command = {"5": "DSPPF PFL({})", "8": "WRKTRN PFL({})"}[option]
        self.run_command(command.format(key))

    def action_create(self):
        self.run_command("CRTPF CLI({})".format(self.client_id))


def confirm_delete_client(screen, client_id, after_delete):
    """Show the client and everything that goes with them, delete if Enter is
    pressed, then call after_delete(message)."""
    broker = screen.broker
    c = broker.find_client(client_id)
    if c is None:
        screen.error("Client {} no longer exists.".format(client_id))
        return

    portfolios = portfolios_for_client(broker, client_id)
    cash = 0
    value = 0
    portfolio_ids = []
    for p in portfolios:
        portfolio_ids.append(p.portfolio_id)
        cash += p.cash
        p_value = total_value(broker, p)
        if p_value is None or value is None:
            value = None
        else:
            value += p_value

    lines = [
        leader("Client") + "  {} {}".format(c.client_id, c.name),
        leader("Email") + "  " + c.email,
        leader("Portfolios") + "  " + (", ".join(portfolio_ids) or "None"),
        leader("Cash in portfolios") + "  " + money(cash),
        leader("Total value") + "  " + money(value),
        "",
    ]
    if portfolios:
        lines.append("WARNING: Deleting this client also deletes their {} portfolio(s),".format(
            len(portfolios)))
        lines.append("including all cash, stocks and transaction history.")
    lines.append("This can't be undone.")

    def delete(ok):
        if not ok:
            return
        try:
            broker.delete_client(client_id)
        except ValueError as exc:
            screen.error(str(exc))
            return
        after_delete("Client {} deleted.".format(client_id))

    screen.app.push_screen(ConfirmScreen("DLTCLI", "Confirm Delete of Client", lines),
                           callback=delete)


def create_client_form(broker) -> EntryScreen:
    def submit(values):
        client = broker.create_client(values["name"], values["email"])
        return "Client {} ({}) created.".format(client.client_id, client.name)

    return EntryScreen("CRTCLI", "Create Client", [
        Field("name", "Client name"),
        Field("email", "Email address"),
    ], submit)
