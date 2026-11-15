"""CommandProcessor: one place that understands CL-style commands.

Every screen's ===> command line and every row option goes through here, so
navigation works the same everywhere. Commands take keyword parameters like
the real thing, e.g.  WRKTRN PFL(P001) TYPE(BUY)   or a bare value: DSPSTK AAPL
"""

import re
from typing import Dict, List, Optional, Tuple

from frontend.screens.clients import ClientDetailsScreen, ClientMenu, create_client_form
from frontend.screens.master import MasterPortfolioScreen
from frontend.screens.portfolios import (PortfolioMenu, PortfolioScreen, cash_form,
                                         create_portfolio_form)
from frontend.screens.saves import SaveMenu, save_game_form
from frontend.screens.stocks import StockDetailsScreen, StockMenu
from frontend.screens.trading import TradingScreen
from frontend.screens.transactions import TransactionMenu
from frontend.screens.watchlist import WatchlistScreen, add_to_watchlist_form
from frontend.screens.health import HealthScreen
from frontend.screens.notes import NotesScreen, add_note_form
from frontend.screens.dividends import pay_dividend_form

PARAM_RE = re.compile(r"([A-Z]+)\(([^)]*)\)")

HELP = ("Commands: MAIN WRKCLI DSPCLI CRTCLI WRKPF DSPPF CRTPF WRKSTK DSPSTK "
        "BUY SELL DEPOSIT WITHDRAW WRKTRN WRKMST WRKSAV SAVGAM WRKWCH ADDWCH DSPHLT WRKNOTE ADDNOTE PAYDIV DSPSIZ SIGNOFF")

# Retain DDS aliases as column-layout preferences; every menu fills the window.
DISPLAY_ALIASES = {"*DS3": "*DS3", "DS3": "*DS3", "80": "*DS3", "24X80": "*DS3",
                   "*DS4": "*DS4", "DS4": "*DS4", "132": "*DS4", "27X132": "*DS4"}


def parse(text: str) -> Tuple[str, Dict[str, str], List[str]]:
    text = text.strip().upper()
    verb, _, rest = text.partition(" ")
    params = {k: v.strip() for k, v in PARAM_RE.findall(rest)}
    positional = PARAM_RE.sub(" ", rest).split()
    return verb, params, positional


class CommandProcessor:
    def __init__(self, app):
        self.app = app

    @property
    def broker(self):
        return self.app.broker

    def execute(self, text: str, origin=None) -> Optional[str]:
        """Run a command. Returns an error message, or None on success."""
        verb, params, positional = parse(text)
        handler = getattr(self, "cmd_" + verb.lower(), None)
        if handler is None:
            return "Command {} not found. Type HELP for a list.".format(verb)
        self.origin = origin
        return handler(params, positional)

    # --- helpers ------------------------------------------------------------
    def _open(self, screen) -> None:
        self.app.push_screen(screen)

    def _open_form(self, screen) -> None:
        """Push an entry form; its completion message lands on the calling screen."""
        origin = self.origin

        def done(result):
            if result and origin is not None and origin.is_attached:
                origin.message(result)

        self.app.push_screen(screen, callback=done)

    @staticmethod
    def _arg(params, positional, key, index=0) -> str:
        if key in params:
            return params[key]
        return positional[index] if len(positional) > index else ""

    def _need_client(self, cid):
        if not cid:
            return None, "Client ID required, e.g. CLI(C001)."
        client = self.broker.find_client(cid)
        return client, None if client else "Client {} not found.".format(cid)

    def _need_portfolio(self, pid):
        if not pid:
            return None, "Portfolio ID required, e.g. PFL(P001)."
        pf = self.broker.master_portfolio.find_portfolio(pid)
        return pf, None if pf else "Portfolio {} not found.".format(pid)

    def _need_stock(self, ticker):
        if not ticker:
            return None, "Ticker required, e.g. STK(AAPL)."
        stock = self.broker.market.get_stock(ticker)
        return stock, None if stock else "Stock {} not found.".format(ticker)

    # --- navigation -----------------------------------------------------------
    def cmd_main(self, params, positional):
        self.app.go_main()

    def cmd_go(self, params, positional):
        if self._arg(params, positional, "MENU") not in ("", "MAIN"):
            return "Only the MAIN menu exists."
        self.app.go_main()

    def cmd_signoff(self, params, positional):
        self.app.exit()

    cmd_exit = cmd_quit = cmd_signoff

    def cmd_dspsiz(self, params, positional):
        """DSPSIZ *DS3 (24x80) or DSPSIZ *DS4 (27x132). No value: toggle."""
        value = self._arg(params, positional, "SIZE")
        if not value:
            mode = "*DS3" if self.app.wide else "*DS4"
        elif value in DISPLAY_ALIASES:
            mode = DISPLAY_ALIASES[value]
        else:
            return "Display size {} not valid. Use *DS3 (24x80) or *DS4 (27x132).".format(value)
        self.app.set_display(mode)
        screen = self.app.screen
        if hasattr(screen, "message"):
            columns, rows = self.app.display_size
            screen.message("Display size is now {} x {} ({}).".format(rows, columns, mode))

    def cmd_help(self, params, positional):
        if self.origin is not None:
            self.origin.message(HELP)

    # --- clients --------------------------------------------------------------
    def cmd_wrkcli(self, params, positional):
        self._open(ClientMenu())

    def cmd_dspcli(self, params, positional):
        client, problem = self._need_client(self._arg(params, positional, "CLI"))
        if problem:
            return problem
        self._open(ClientDetailsScreen(client.client_id))

    def cmd_crtcli(self, params, positional):
        self._open_form(create_client_form(self.broker))

    # --- portfolios -----------------------------------------------------------
    def cmd_wrkpf(self, params, positional):
        cid = self._arg(params, positional, "CLI")
        if cid:
            _, problem = self._need_client(cid)
            if problem:
                return problem
        self._open(PortfolioMenu(client_id=cid))

    def cmd_dsppf(self, params, positional):
        pf, problem = self._need_portfolio(self._arg(params, positional, "PFL"))
        if problem:
            return problem
        self._open(PortfolioScreen(pf.portfolio_id))

    def cmd_crtpf(self, params, positional):
        self._open_form(create_portfolio_form(self.broker, self._arg(params, positional, "CLI")))

    def _cash(self, params, positional, kind):
        pf, problem = self._need_portfolio(self._arg(params, positional, "PFL"))
        if problem:
            return problem
        self._open_form(cash_form(self.broker, pf.portfolio_id, kind, params.get("AMT", "")))

    def cmd_deposit(self, params, positional):
        return self._cash(params, positional, "DEPOSIT")

    def cmd_withdraw(self, params, positional):
        return self._cash(params, positional, "WITHDRAW")

    # --- stocks and trading -------------------------------------------------
    def cmd_wrkstk(self, params, positional):
        self._open(StockMenu(search=self._arg(params, positional, "STK")))

    def cmd_dspstk(self, params, positional):
        stock, problem = self._need_stock(self._arg(params, positional, "STK"))
        if problem:
            return problem
        self._open(StockDetailsScreen(stock.ticker))

    def _trade(self, params, positional, action):
        self._open(TradingScreen(
            action=action,
            portfolio_id=params.get("PFL", ""),
            ticker=params.get("STK", positional[0] if positional else ""),
            shares=params.get("QTY", ""),
        ))

    def cmd_buy(self, params, positional):
        return self._trade(params, positional, "BUY")

    def cmd_sell(self, params, positional):
        return self._trade(params, positional, "SELL")

    # --- reporting ------------------------------------------------------------
    def cmd_wrktrn(self, params, positional):
        self._open(TransactionMenu(
            portfolio=params.get("PFL", ""),
            client=params.get("CLI", ""),
            ticker=params.get("STK", ""),
            kind=params.get("TYPE", ""),
        ))

    def cmd_wrkmst(self, params, positional):
        self._open(MasterPortfolioScreen())

    # --- portfolio health, notes, dividends ------------------------------------
    def cmd_dsphlt(self, params, positional):
        """DSPHLT PFL(P001) - portfolio health (user story 14)."""
        pf, problem = self._need_portfolio(self._arg(params, positional, "PFL"))
        if problem:
            return problem
        self._open(HealthScreen(pf.portfolio_id))

    def cmd_wrknote(self, params, positional):
        """WRKNOTE PFL(P001) - a portfolio's notes (user story 22)."""
        pf, problem = self._need_portfolio(self._arg(params, positional, "PFL"))
        if problem:
            return problem
        self._open(NotesScreen(pf.portfolio_id))

    def cmd_addnote(self, params, positional):
        self._open_form(add_note_form(self.broker, self._arg(params, positional, "PFL").upper()))

    def cmd_paydiv(self, params, positional):
        """PAYDIV STK(KO) - pay a dividend to everyone who owns the stock (user story 18)."""
        self._open_form(pay_dividend_form(self.broker, self._arg(params, positional, "STK").upper()))

    # --- watchlist ------------------------------------------------------------
    def cmd_wrkwch(self, params, positional):
        self._open(WatchlistScreen())

    def cmd_addwch(self, params, positional):
        """ADDWCH opens the add form; ADDWCH STK(X) fills in the ticker."""
        self._open_form(add_to_watchlist_form(self.broker, self._arg(params, positional, "STK")))

    # --- saved games ----------------------------------------------------------
    def cmd_wrksav(self, params, positional):
        self._open(SaveMenu())

    def cmd_savgam(self, params, positional):
        """SAVGAM opens the save form; SAVGAM NAME(X) fills in the name."""
        self._open_form(save_game_form(self.broker, self._arg(params, positional, "NAME")))
