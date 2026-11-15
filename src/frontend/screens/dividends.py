"""Dividends (user story 18): PAYDIV pays a dividend to every portfolio that owns
a stock. Each payout is dividend per share x shares owned, added to that
portfolio's cash and recorded as a DIVIDEND transaction."""

from frontend.base import EntryScreen, Field
from frontend.queries import money


def pay_dividend_form(broker, ticker: str = "") -> EntryScreen:
    def submit(values):
        ticker = values["ticker"].strip().upper()
        try:
            amount = float(values["amount"].replace("$", "").strip())
        except ValueError:
            raise ValueError("Dividend per share must be a number, like 0.51.")

        transactions = broker.pay_dividend(ticker, amount)
        total = 0.0
        for transaction in transactions:
            total += transaction.get_total_amount()
        return "Paid {} in {} dividends to {} portfolio(s).".format(
            money(total), ticker, len(transactions))

    hint = ""
    if ticker:
        portfolios, shares = broker.holders_of(ticker)
        hint = "{} shares owned".format(shares)

    return EntryScreen("PAYDIV", "Pay Dividend", [
        Field("ticker", "Stock ticker", ticker, hint or "e.g. KO"),
        Field("amount", "Dividend per share", "", "e.g. 0.51"),
    ], submit)
