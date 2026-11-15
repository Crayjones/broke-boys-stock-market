**Authors:** Kedrick Gilliam, Cameron Jones, Kade DeBord<br>
**Program Name:** Broke Boys Stock Market<br>
**GitHub Repository**: [Broke Boys Stock Market](https://github.com/tntechcsc/csc-2310-semester-project-semester-project-group-7)

**Purpose:** Broke Money Sim is a stock brokerage simulator that allows the player to manage fictional client portfolios using real stock market data retrieved from the Alpaca Stocks API. The program tracks client funds, stock holdings, portfolio values, and simulated brokerage transactions. It does not purchase real stocks or use real money.

**High-Level Features:**<br>
- Client Management: Stores fictional client information and associates each client with an individual investment portfolio. 
- Portfolio Tracking: Tracks each client’s available cash, stock holdings, average purchase prices, and total portfolio value.
- Stock Market Data: Retrieves current stock prices, company information, bid and ask prices, latest trade information, and historical daily prices from the Alpaca Stocks API.
- Simulated Trading: Allows the player to purchase and sell stocks using each client’s simulated cash balance.
- Transaction History: Records stock purchases, stock sales, deposits, withdrawals, and dividend payouts for each client portfolio.
- Portfolio Calculations: Calculates the current value, profit or loss, and percentage return of each client’s portfolio.
- Data Storage: Stores client, portfolio, stock, and transaction information in JSON files.
- Saving and Loading: Automatically saves the game after every change and when the player signs off, and automatically loads the most recent save at startup. Loaded portfolios are updated to the current market prices, and the player can manage saves or save the current game from the main menu.
- Watchlist: Lets the player keep a list of stocks they are interested in, with live prices and the day's change, to decide whether a stock is worth investing in.
- Portfolio Health: Shows a health summary for each portfolio (Strong, Stable, Weak, or Critical) based on its return, along with its value, cash, profit or loss, dividends received, and largest holding.
- Price Timeframes: Lets the player switch a stock's price chart between 1 week, 1 month, 3 months, and 1 year to compare short-term and long-term trends.
- Dividends: Pays a dividend to every portfolio that owns a stock. Each payout is the dividend per share multiplied by the number of shares owned, and it is added to that portfolio's available cash.
- Portfolio Notes: Lets the player add dated notes to each portfolio to keep track of strategies or deadlines.
- Client and Portfolio Removal: Lets the player delete a client or a portfolio after confirming. Deleting a client also deletes their portfolios.

> A complete list of planned features is outlined in user_stories.md.

---

## Running the Program

1. Install the requirements: `pip install -r requirements.txt`
2. Create a file named `.env` in `src/backend/`
3. Ask creators for keys to run Alpaca Stocks API for Live-Time Stocks
4. From the `src` folder, run `python main.py`.

---

## Main Menu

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

Other screens are opened with options on a list:
* **Work with Clients:** `2`=Display, `4`=Delete, `5`=Portfolios, `8`=Transactions
* **Work with Portfolios:** `4`=Delete, `5`=Work with, `6`=Buy, `7`=Notes (`WRKNOTE`), `8`=Transactions, `9`=Health (`DSPHLT`)
* **Work with Stocks:** `2`=Display, `6`=Buy, `7`=Pay dividend (`PAYDIV`), `8`=Add to watchlist
* **Display Stock:** `F8` changes the chart's timeframe (1W, 1M, 3M, 1Y), and `F10` shows the full-screen chart.

---

## Saved Games (`data/saves/`)

* **What it is:** One JSON file per saved game, named after the save (e.g., `AUTOSAVE.json` or `BEFORE-BOWLING.json`).
* **Why we need it:** Saving lets the player close the program and continue their last game later. The `AUTOSAVE` file is written after every change and at sign off, and manual saves act as checkpoints the player can load at any time.
* **Details included:**
* `SaveName`, `AutoSave`, `SavedAt`, `Description`: Information about the save itself.
* `clients`: Each client's `Name`, `Email`, and `AccountCreated`.
* `portfolios`: Each portfolio's `ClientID`, `CashBalance`, `NetBalance`, `Holdings`, `AveragePrices`, and `Notes`.
* `transactions`: Every transaction (`DEPOSIT`, `WITHDRAW`, `BUY`, `SELL`, or `DIVIDEND`) with its `TransactionID`, `PortfolioID`, `Ticker`, `Shares`, `Price`, `TotalAmount`, and `Timestamp`.
* `watchlist`: The tickers on the player's watchlist.

> Saved games are personal to each player, so `data/saves/` is listed in `.gitignore`.

---

## Overview of the Data File (`data/stock_data.json`)

```text
stock_data.json
├── clients      -> Directory containing only personal user identity details
├── portfolios   -> Financial accounts tracking cash balances and stock holdings
├── stocks       -> Company details, live pricing metrics, latest exchange trades, dividends, and price history logs per stock
└── transactions -> Unified ledger recording brokerage client actions (cash deposits and stock purchases)

```

---

## Detailed Data Breakdown

### 1. `clients`

* **What it is:** Our user directory, containing exclusively personal identity information (PII).
* **Why we need it:** By separating identity from portfolio holdings, roles are clarified so that user records remain strictly focused on profile metadata.
* **Details included:**
* `ClientID`: A unique identification code given to each user (e.g., `C001` through `C006`).
* `Name`: The user's full legal name.
* `Email`: The user's contact email address.
* `AccountCreated`: The date and time the user signed up.

### 2. `portfolios`

* **What it is:** A collection of financial accounts tracking cash balances and active stock holdings.
* **Why we need it:** Client `C001` through `C006` represent individual user investment portfolios.
* **Details included:**
* `CashBalance`: Unspent cash sitting in the account waiting to be invested.
* `NetBalance`: The total combined worth of the account, calculated as the cash balance plus the current market value of all held stocks.
* `Holdings`: A mapping showing which stocks are owned and how many shares are possessed.

### 3. `stocks`

* **What it is:** The current market price board enhanced with historical records, dividend logs, and live exchange trade details.
* **Why we need it:** Consolidating company metadata, live pricing metrics, latest exchange execution details, dividends, and daily price history into a single entry per ticker keeps all stock-related telemetry organized.
* **Details included:**
* `CompanyName`: The full name of the company or ETF.
* `Sector`: The industry the company belongs to or asset type.
* `LatestPrice`, `BidPrice`, `AskPrice`, `DayRange`, `Currency`: Real-time pricing metrics.
* `LatestTrade`: Live exchange trade telemetry including TradeID, Price, Shares, Timestamp, and ExchangeDetails.
* `PriceHistory`: A nested logbook of past daily prices (Date, Open, High, Low, Close, Volume) for that specific stock.
* `Dividends`: A list of cash payouts given back to shareholders over time.

### 4. `transactions`

* **What it is:** A single, combined activity log exclusively tracking financial events performed by brokerage clients.
* **Why we need it:** Keeping brokerage internal account receipts (like cash deposits and stock purchases) separate from exchange market trades allows for easy filtering and searching by client.
* **Details included:**
* `TransactionID`: A unique code for the event or trade.
* `ClientID`: The ID of the user who made the move.
* `Type`: The kind of action that happened (such as a cash `DEPOSIT` or stock purchase `BUY`).
* `Ticker`: The symbol of the company involved.
* `Shares`: How many shares were bought or sold.
* `Price`: The price per share.
* `TotalAmount`: The total money involved.
* `Timestamp`: The exact date and time the event took place.
