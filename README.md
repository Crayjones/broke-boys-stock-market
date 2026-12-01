<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.png">
    <img src="assets/logo-light.png" alt="Broke Boys Stock Market: real prices, fake money." width="560">
  </picture>
</p>

<p align="center">
  A stock brokerage simulator for the terminal, styled after an IBM i green screen.<br>
  Manage fictional clients and portfolios using live prices from the Alpaca Stocks API.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white">
  <img alt="Textual" src="https://img.shields.io/badge/UI-Textual-30D47A">
  <img alt="Alpaca" src="https://img.shields.io/badge/data-Alpaca%20Stocks%20API-FFD43B">
</p>

---

**Authors:** Kedrick Gilliam, Cameron Jones, Kade DeBord<br>
**Program Name:** Broke Boys Stock Market<br>
**GitHub Repository:** [Broke Boys Stock Market](https://github.com/tntechcsc/csc-2310-semester-project-semester-project-group-7)

## Purpose

Broke Boys Stock Market lets the player act as a broker who manages fictional client portfolios using real stock market data from the Alpaca Stocks API. The program tracks client funds, stock holdings, portfolio values, and simulated brokerage transactions. It never buys real stocks or uses real money.

## Features

- **Client Management:** Stores fictional client information and gives each client one or more investment portfolios.
- **Portfolio Tracking:** Tracks each portfolio's available cash, stock holdings, average purchase prices, and total value.
- **Stock Market Data:** Retrieves current prices, company names, bid and ask prices, the day's range, and daily price history from the Alpaca Stocks API. Prices refresh in the background every few seconds.
- **Simulated Trading:** Buys and sells stocks with each portfolio's simulated cash. You can't spend more cash than a portfolio has or sell more shares than it owns.
- **Transaction History:** Records every deposit, withdrawal, purchase, and sale, and lets you filter by portfolio, client, ticker, or type.
- **Portfolio Calculations:** Calculates each portfolio's current value, profit or loss, and percentage return.
- **Portfolio Health:** Rates each portfolio Strong, Stable, Weak, or Critical based on its return, and shows its value, cash, profit or loss, change today, and largest holding.
- **Master Portfolio:** Shows the cash and stocks across every portfolio in one place.
- **Price Timeframes:** Switches a stock's price chart between 1 week, 1 month, 3 months, and 1 year.
- **Watchlist:** Keeps a list of stocks you're interested in, with live prices and the day's change.
- **Portfolio Notes:** Adds dated notes to a portfolio to keep track of strategies or deadlines.
- **Client and Portfolio Removal:** Deletes a client or portfolio after confirming. Deleting a client also deletes their portfolios.
- **Saving and Loading:** Saves automatically after every change and at sign off, and loads the most recent save at startup. Loaded portfolios are updated to current market prices. You can also make named saves and load them from the main menu.

> The full list of planned features is in [`design/user_stories.md`](design/user_stories.md).

---

## Running the Program

You'll need Python 3.9 or newer and a free [Alpaca](https://alpaca.markets/) account for market data.

1. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. In the project root, copy `.env.example` to `.env` and fill in your Alpaca keys (ask the creators for keys, or use your own paper-trading keys):
   ```ini
   API_KEY=your-alpaca-api-key
   SECRET_KEY=your-alpaca-secret-key
   TICKERS=AAPL,MSFT,KO,...
   ```
   `TICKERS` is the comma-separated list of stocks the market tracks. `.env.example` already lists the default 49.
   `.env` is listed in `.gitignore`. Never commit your keys.
3. From the project root, run:
   ```bash
   python main.py
   ```

---

## Using the Program

Every screen has a command line (`===>`). Type a menu number or a command and press Enter. Commands also take parameters, for example `WRKTRN PFL(P001) TYPE(BUY)` or `DSPSTK AAPL`. Type `HELP` to list every command.

### Main menu

| Option | Screen | Command |
|---|---|---|
| 1 | Work with clients | `WRKCLI` |
| 2 | Work with portfolios | `WRKPF` |
| 3 | Work with stocks | `WRKSTK` |
| 4 | Work with transactions | `WRKTRN` |
| 5 | Master portfolio overview | `WRKMST` |
| 6 | Manage saved games | `WRKSAV` |
| 7 | Save current game | `SAVGAM` |
| 8 | Work with watchlist | `WRKWCH` |
| 90 | Sign off | `SIGNOFF` |

### List options

On list screens, type an option number next to a row and press Enter.

| Screen | Options |
|---|---|
| Work with Clients | `2`=Display, `4`=Delete, `5`=Portfolios, `8`=Transactions |
| Work with Portfolios | `4`=Delete, `5`=Work with, `6`=Buy, `7`=Notes (`WRKNOTE`), `8`=Transactions, `9`=Health (`DSPHLT`) |
| Work with Stocks | `2`=Display, `6`=Buy, `8`=Add to watchlist |
| Work with Watchlist | `2`=Display, `4`=Remove, `6`=Buy |
| Work with Transactions | `5`=Portfolio, `6`=Client, `7`=Stock |
| Manage Saved Games | `1`=Load, `2`=Overwrite with current game, `4`=Delete |

### Function keys

| Key | Action |
|---|---|
| `F3` | Back to the main menu |
| `F5` | Refresh |
| `F6` | Create (client, portfolio, note, or save, depending on the screen) |
| `F12` / `Esc` | Cancel and go back one screen |
| `PgUp` / `PgDn` | Page through long lists |

On **Display Stock**, `F6` buys, `F7` sells, `F8` changes the chart's timeframe (1W, 1M, 3M, 1Y), and `F10` shows the full-screen chart. On **Display Portfolio**, `F8` deposits cash and `F9` withdraws it.

---

## Project Structure

```text
.
├── assets/                 Logo and project board images
├── data/
│   ├── saves/              Saved games (created at runtime, ignored by git)
│   ├── stock_data.json     Sample data showing the data model
│   └── data.json           Sample exchange trade data
├── design/                 Class diagram, user stories, and implementation plan
├── main.py                 Entry point
├── .env.example            Template for .env (Alpaca keys and the tracked tickers)
└── src/
    ├── backend/            Broker, Client, Portfolio, Transaction, Stock, Stock_Market, DataManager
    └── frontend/           Textual app, command processor, and one module per screen
```

The **backend** holds the program's logic and talks to the Alpaca API. The **frontend** is a [Textual](https://textual.textualize.io/) app that only reads from the backend through `backend_adapter.py`, and every change goes through the `Broker`.

---

## Saved Games (`data/saves/`)

* **What it is:** One JSON file per saved game, named after the save (for example `AUTOSAVE.json` or `BEFORE-BOWLING.json`).
* **Why we need it:** Saving lets the player close the program and continue their last game later. `AUTOSAVE` is written after every change and at sign off, and named saves act as checkpoints the player can load at any time.
* **Details included:**
  * `SaveName`, `AutoSave`, `SavedAt`, `Description`: Information about the save itself.
  * `clients`: Each client's `Name`, `Email`, and `AccountCreated`.
  * `portfolios`: Each portfolio's `ClientID`, `CashBalance`, `NetBalance`, `Holdings`, `AveragePrices`, and `Notes`.
  * `transactions`: Every transaction (`DEPOSIT`, `WITHDRAW`, `BUY`, or `SELL`) with its `TransactionID`, `PortfolioID`, `Ticker`, `Shares`, `Price`, `TotalAmount`, and `Timestamp`.
  * `watchlist`: The tickers on the player's watchlist.

> Saved games are personal to each player, so `data/saves/` is listed in `.gitignore`. Saves made before dividends were removed still load; their old dividend records are skipped.

---

## Sample Data Model (`data/stock_data.json`)

This file is a reference example of how the program's data fits together. The program doesn't read it at runtime; live prices come from Alpaca and your game lives in `data/saves/`.

```text
stock_data.json
├── clients      -> Personal details for each client
├── portfolios   -> Cash balances and stock holdings
├── stocks       -> Company details, pricing, latest trade, and price history per stock
└── transactions -> Ledger of client actions (deposits, purchases, and sales)
```

### 1. `clients`

* **What it is:** The client directory, holding only personal identity information.
* **Why we need it:** Keeping identity separate from holdings keeps client records focused on profile details.
* **Details included:**
  * `ClientID`: A unique code for each client (for example `C001` through `C006`).
  * `Name`: The client's full name.
  * `Email`: The client's email address.
  * `AccountCreated`: When the client signed up.

### 2. `portfolios`

* **What it is:** The financial accounts that track cash and stock holdings.
* **Why we need it:** Each portfolio belongs to a client, and a client can have more than one.
* **Details included:**
  * `CashBalance`: Unspent cash waiting to be invested.
  * `NetBalance`: The account's total worth: cash plus the current market value of all held stocks.
  * `Holdings`: Which stocks are owned and how many shares of each.

### 3. `stocks`

* **What it is:** The market price board, with each stock's latest trade and recent price history.
* **Why we need it:** Keeping company details, prices, the latest trade, and daily history in one entry per ticker keeps stock data organized.
* **Details included:**
  * `CompanyName`: The full name of the company or ETF.
  * `Sector`: The company's industry or asset type.
  * `LatestPrice`, `BidPrice`, `AskPrice`, `DayRange`, `Currency`: Current pricing.
  * `LatestTrade`: The latest exchange trade, including its TradeID, Price, Shares, Timestamp, and ExchangeDetails.
  * `PriceHistory`: Past daily prices (Date, Open, High, Low, Close, Volume).

### 4. `transactions`

* **What it is:** One combined log of the financial actions taken for clients.
* **Why we need it:** Keeping brokerage records (like deposits and purchases) separate from exchange trades makes it easy to filter and search by client.
* **Details included:**
  * `TransactionID`: A unique code for the transaction.
  * `ClientID`: The client the transaction belongs to.
  * `Type`: The kind of action (`DEPOSIT`, `WITHDRAW`, `BUY`, or `SELL`).
  * `Ticker`: The stock involved, if any.
  * `Shares`: How many shares were bought or sold.
  * `Price`: The price per share.
  * `TotalAmount`: The total money involved.
  * `Timestamp`: When the transaction happened.

---

<p align="center"><sub>Real prices. Fake money. No real stocks are bought or sold.</sub></p>