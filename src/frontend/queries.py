"""Read-only helpers that turn backend objects into what the screens display.

Every screen goes through these instead of poking at backend internals, so if
the real backend names things differently, this is the main file to adjust.
"""

from typing import Dict, List, Optional

from rich.text import Text


# --- formatting --------------------------------------------------------------

def money(amount: Optional[float]) -> str:
    if amount is None:
        return "N/A"
    sign = "-" if amount < 0 else ""
    return "{}${:,.2f}".format(sign, abs(amount))


def right(value) -> Text:
    """Right-align a cell value (numbers read better that way)."""
    return Text(str(value), justify="right")


def signed(amount: Optional[float], pct: Optional[float] = None) -> Text:
    if amount is None:
        return Text("N/A", justify="right")
    text = "{:+,.2f}".format(amount)
    if pct is not None:
        text += " ({:+.2f}%)".format(pct)
    return Text(text, justify="right", style="#4ce64c" if amount >= 0 else "#ff5f5f")


def leader(label: str, width: int = 30) -> str:
    """IBM i style dot leader: 'Client name . . . . . :'"""
    text = label + " "
    for col in range(len(text), width - 1):
        text += "." if col % 2 else " "
    return text + ":"


# --- derived data --------------------------------------------------------------

def client_name(broker, client_id: str) -> str:
    client = broker.find_client(client_id)
    return client.name if client else "?"


def portfolios_for_client(broker, client_id: str) -> List:
    return [p for p in broker.master_portfolio.get_portfolios() if p.client_id == client_id]


def price_of(broker, ticker: str) -> Optional[float]:
    stock = broker.market.get_stock(ticker)
    return stock.price if stock else None


def holdings_value(broker, portfolio) -> Optional[float]:
    total = 0.0
    for ticker, shares in portfolio.holdings.items():
        price = price_of(broker, ticker)
        if price is None:
            return None
        total += shares * price
    return total


def total_value(broker, portfolio) -> Optional[float]:
    invested = holdings_value(broker, portfolio)
    return portfolio.cash + invested if invested is not None else None


def aggregate_holdings(broker) -> Dict[str, Dict[str, int]]:
    """ticker -> {"shares": total shares, "holders": number of portfolios}."""
    totals: Dict[str, Dict[str, int]] = {}
    for p in broker.master_portfolio.get_portfolios():
        for ticker, shares in p.holdings.items():
            entry = totals.setdefault(ticker, {"shares": 0, "holders": 0})
            entry["shares"] += shares
            entry["holders"] += 1
    return totals


def filter_transactions(broker, portfolio="", client="", ticker="", kind="") -> List:
    txns = broker.get_transactions()
    if portfolio:
        txns = [t for t in txns if t.portfolio_id == portfolio]
    if client:
        txns = [t for t in txns if t.client_id == client]
    if ticker:
        txns = [t for t in txns if t.ticker == ticker]
    if kind:
        txns = [t for t in txns if t.type == kind]
    return sorted(txns, key=lambda t: t.timestamp, reverse=True)


def format_table(columns, rows, gap: int = 2, max_width: Optional[int] = None):
    """Lay out (key, label) columns and rows of cells as fixed-width text lines.

    Returns (header, lines). A cell made with right() or signed() stays
    right-aligned and keeps its colour; anything else is left-aligned.
    """
    texts = [[c.copy() if isinstance(c, Text) else Text(str(c)) for c in row] for row in rows]
    labels = [label for _, label in columns]
    widths = [max([len(label)] + [row[i].cell_len for row in texts])
              for i, label in enumerate(labels)]
    if max_width is not None:
        excess = sum(widths) + gap * (len(widths) - 1) - max_width
        descriptive = [i for i, (key, _) in enumerate(columns)
                       if key in {"name", "owner", "email", "sector", "description"}]
        for i in sorted(descriptive, key=lambda i: widths[i], reverse=True):
            if excess <= 0:
                break
            reduction = min(excess, widths[i] - len(labels[i]))
            widths[i] -= reduction
            excess -= reduction
    aligns = [(texts[0][i].justify if texts and texts[0][i].justify else "left")
              for i in range(len(labels))]

    def join(cells):
        line = Text()
        for i, cell in enumerate(cells):
            if i:
                line.append(" " * gap)
            cell.truncate(widths[i], overflow="ellipsis")
            cell.align(aligns[i], widths[i])
            line.append_text(cell)
        return line

    header = join([Text(label) for label in labels])
    return header, [join(row) for row in texts]
