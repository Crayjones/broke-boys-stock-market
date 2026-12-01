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

## How to Run

You'll need **Python 3.9 or newer** and a free [Alpaca](https://alpaca.markets/) account for market data.

**Libraries** (all listed in `requirements.txt`):

| Library | Used for |
|---|---|
| [`textual`](https://textual.textualize.io/) | The terminal interface |
| [`alpaca-py`](https://github.com/alpacahq/alpaca-py) | Live and historical stock prices |
| [`python-dotenv`](https://pypi.org/project/python-dotenv/) | Reading the API keys and tickers from `.env` |

1. Install the libraries:
   ```bash
   pip install -r requirements.txt
   ```
2. In the project root, copy `.env.example` to `.env` and fill in your Alpaca keys (ask the creators for keys, or use your own paper-trading keys):
   ```ini
   API_KEY=your-alpaca-api-key
   SECRET_KEY=your-alpaca-secret-key
   TICKERS=AAPL,MSFT,KO,...
   ```
   `TICKERS` is the comma-separated list of stocks the market tracks. Never commit your real keys.
3. From the project root, run:
   ```bash
   python main.py
   ```

---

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

## Project Documents

| Document | Location |
|---|---|
| User Stories (MoSCoW) | [`design/user_stories.md`](design/user_stories.md) |
| Class Diagram | [`design/class_diagram.drawio`](design/class_diagram.drawio) and [`design/class_diagram.png`](design/class_diagram.png) |
| Iteration Reports (Iterations 3, 4, and 5) | [`design/implementation_plan.md`](design/implementation_plan.md) |
| Presentation Slides | [`presentation/OOP_Presentation.pptx`](presentation/OOP_Presentation.pptx) |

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

## Class Diagram

![Class diagram](design/class_diagram.png)

The editable version is [`design/class_diagram.drawio`](design/class_diagram.drawio).

### Major Classes and Their Relationships

| Class | Responsibility | Relationships |
|---|---|---|
| **Broker** | The front door for every action: creating and deleting clients and portfolios, deposits, withdrawals, trades, notes, the watchlist, and portfolio health. | Owns the **MasterPortfolio** (1 to 1) and holds every **Client** (1 to 0..\*) in a dictionary keyed by client ID. Uses **Stock_Market** for prices. |
| **Client** | Stores a client's ID, name, email, and account creation date. | Owns 0..\* **Portfolios**. A new client starts with none. |
| **Portfolio** | Tracks cash, holdings, average purchase prices, notes, and value. Does the math for deposits, withdrawals, buys, and sells, and calculates profit or loss and health. | Belongs to one **Client** and appears in the **MasterPortfolio**. Owns one **TransactionLog**. Reads prices from **Stock** objects. |
| **MasterPortfolio** | Collects every portfolio for combined cash, holdings, and value. | Aggregates 0..\* **Portfolios**. |
| **TransactionLog** | Keeps a portfolio's transactions and filters them by type or date. | Owns 0..\* **Transactions**. |
| **Transaction** | One deposit, withdrawal, buy, or sell, with its amount and timestamp. | Refers to a **Stock** by ticker for buys and sells. |
| **Stock_Market** | Loads quotes for every tracked ticker from Alpaca in one batched request, refreshes them on a background thread every 5 seconds, and fetches price history on request. | Owns one **Stock** per ticker (1 to 0..\*). |
| **Stock** | One stock's ticker, company name, latest, bid, and ask prices, day range, and daily closes. | Owned by **Stock_Market**. |
| **DataManager** | Saves and loads games as JSON files in `data/saves/`, with **SaveInfo** (a summary for the save list) and **LoadReport** (each portfolio's value when it was saved). | Uses the **Broker** to read and restore the game, but isn't stored on it. |
| **StockApp** | The Textual interface. | Talks to the backend only through the **Broker**, so the frontend and backend stay separate. |

**Why it's built this way:** every change goes through the Broker, so a portfolio that sits in both a Client and the MasterPortfolio is always the same object and never falls out of sync. Saving (DataManager) and the interface (StockApp) are kept apart from the trading logic, so either one can change without touching the backend.

---

## Design and Data Changes

These are the most significant changes from our original design. Every change is described in detail in the [iteration reports](design/implementation_plan.md).

**Iteration 3: first build**
- Moved buy and sell orders from Portfolio into **Broker**, so the matching Portfolio objects in Client and MasterPortfolio stay in sync.
- Changed Broker's `clients` from a list to a dictionary keyed by client ID, so a client can be found by ID.
- Replaced `open_portfolio()` with `create_portfolio()` and `find_portfolio()`, because a client can have several portfolios (or none).
- Renamed `add_client()` to `create_client()` and `refresh_prices()` to `update_all_stocks()`, which loads every stock in one batched request instead of one request per stock.
- Removed the `Sector` attribute, because the Alpaca API doesn't provide it. Also removed `search()`, `get_price()`, `update_quote()`, `matches()`, and `get_all_transactions()`, which were never needed.
- Moved DataManager to Iteration 4, because it didn't fit in the time we had.

**Iteration 4: saving, health, and extras**
- Added **DataManager**, **SaveInfo**, and **LoadReport** for auto-save and auto-load. DataManager uses the Broker instead of being a Broker attribute.
- Added `to_dict()` to Client, Portfolio, and Transaction, and `Portfolio.restore()`, so games can be saved and loaded without recording new transactions.
- Moved the watchlist into Broker. It had been outside the class and used `input()` and `print()`, which don't work with the interface.
- Added portfolio health, notes, deleting clients and portfolios, and `get_price_history()` for the price timeframes.
- Replaced the command-line prompts with the Textual interface.

**Iteration 5: cleanup**
- **Removed dividends** (user story 18): the `DIVIDEND` transaction type, `pay_dividend()`, and the dividend line on the health screen. Saves made before this still load; their old dividend records are skipped.
- Refactored Broker so the "does this client, portfolio, or stock exist?" checks live in one place instead of in every method.
- Moved `main.py` and `.env` to the project root, and moved the ticker list into `.env` so it's easy to change.

---

## Project Structure

```text
.
├── assets/                 Logo and project board images
├── data/
│   ├── saves/              Saved games (created at runtime, ignored by git)
│   ├── stock_data.json     Sample data showing the data model
│   └── data.json           Sample exchange trade data
├── design/
│   ├── class_diagram.drawio
│   ├── class_diagram.png
│   ├── implementation_plan.md   Iteration reports
│   └── user_stories.md
├── presentation/           Final presentation slides
├── main.py                 Entry point
├── requirements.txt        Libraries to install
├── .env.example            Template for .env (Alpaca keys and the tracked tickers)
└── src/
    ├── backend/            Broker, Client, Portfolio, Transaction, Stock, Stock_Market, DataManager
    └── frontend/           Textual app, command processor, and one module per screen
```

---

## Data Files

### Saved Games (`data/saves/`)

* **What it is:** One JSON file per saved game, named after the save (for example `AUTOSAVE.json` or `BEFORE-BOWLING.json`).
* **Why we need it:** Saving lets the player close the program and continue their last game later. `AUTOSAVE` is written after every change and at sign off, and named saves act as checkpoints the player can load at any time.
* **Details included:**
  * `SaveName`, `AutoSave`, `SavedAt`, `Description`: Information about the save itself.
  * `clients`: Each client's `Name`, `Email`, and `AccountCreated`.
  * `portfolios`: Each portfolio's `ClientID`, `CashBalance`, `NetBalance`, `Holdings`, `AveragePrices`, and `Notes`.
  * `transactions`: Every transaction (`DEPOSIT`, `WITHDRAW`, `BUY`, or `SELL`) with its `TransactionID`, `PortfolioID`, `Ticker`, `Shares`, `Price`, `TotalAmount`, and `Timestamp`.
  * `watchlist`: The tickers on the player's watchlist.

> Saved games are personal to each player, so `data/saves/` is listed in `.gitignore`.

### Sample Data Model (`data/stock_data.json`)

This file is a reference example of how the program's data fits together. We wrote it while designing the program, so it shows the original data model. The program doesn't read it at runtime; live prices come from Alpaca and your game lives in `data/saves/`.

```text
stock_data.json
├── clients      -> Personal details for each client
├── portfolios   -> Cash balances and stock holdings
├── stocks       -> Company details, pricing, latest trade, and price history per stock
└── transactions -> Ledger of client actions (deposits, purchases, and sales)
```

#### 1. `clients`

* **What it is:** The client directory, holding only personal identity information.
* **Why we need it:** Keeping identity separate from holdings keeps client records focused on profile details.
* **Details included:**
  * `ClientID`: A unique code for each client (for example `C001` through `C006`).
  * `Name`: The client's full name.
  * `Email`: The client's email address.
  * `AccountCreated`: When the client signed up.

#### 2. `portfolios`

* **What it is:** The financial accounts that track cash and stock holdings.
* **Why we need it:** Each portfolio belongs to a client, and a client can have more than one.
* **Details included:**
  * `CashBalance`: Unspent cash waiting to be invested.
  * `NetBalance`: The account's total worth: cash plus the current market value of all held stocks.
  * `Holdings`: Which stocks are owned and how many shares of each.

#### 3. `stocks`

* **What it is:** The market price board, with each stock's latest trade and recent price history.
* **Why we need it:** Keeping company details, prices, the latest trade, and daily history in one entry per ticker keeps stock data organized.
* **Details included:**
  * `CompanyName`: The full name of the company or ETF.
  * `Sector`: The company's industry or asset type. *(Dropped from the final program because Alpaca doesn't provide it.)*
  * `LatestPrice`, `BidPrice`, `AskPrice`, `DayRange`, `Currency`: Current pricing.
  * `LatestTrade`: The latest exchange trade, including its TradeID, Price, Shares, Timestamp, and ExchangeDetails.
  * `PriceHistory`: Past daily prices (Date, Open, High, Low, Close, Volume).

#### 4. `transactions`

* **What it is:** One combined log of the financial actions taken for clients.
* **Why we need it:** Keeping brokerage records (like deposits and purchases) separate from exchange trades makes it easy to filter and search by client.
* **Details included:**
  * `TransactionID`: A unique code for the transaction.
  * `ClientID`: The client the transaction belongs to. *(The final program uses `PortfolioID`, because a client can have more than one portfolio.)*
  * `Type`: The kind of action (`DEPOSIT`, `WITHDRAW`, `BUY`, or `SELL`).
  * `Ticker`: The stock involved, if any.
  * `Shares`: How many shares were bought or sold.
  * `Price`: The price per share.
  * `TotalAmount`: The total money involved.
  * `Timestamp`: When the transaction happened.

### Sample Exchange Trades (`data/data.json`)

* **What it is:** The latest exchange trade for a few stocks, in the shape Alpaca returns it.
* **Why we need it:** It shows the raw market data the program works from before it becomes a `Stock`.
* **Details included:** For each ticker under `trades`: `TradeID`, `TradePrice`, `TradeSize`, `TradeTime`, `ExchangeCode`, `TradeConditionCodes`, and `MarketTapeDesignation`.

---

<p align="center"><sub>Real prices. Fake money. No real stocks are bought or sold.</sub></p>