**Authors:** Kedrick Gilliam, Cameron Jones, Kade DeBord<br>
**Program Name:** Broke Boys Stock Market<br>
**GitHub Repository**: [Broke Boys Stock Market](https://github.com/tntechcsc/csc-2310-semester-project-semester-project-group-7)

**Purpose:** Broke Money Sim is a stock brokerage simulator that allows the player to manage fictional client portfolios using real stock market data retrieved from the Alpaca Stocks API. The program tracks client funds, stock holdings, portfolio values, and simulated brokerage transactions. It does not purchase real stocks or use real money.

**High-Level Features:**<br>
- Client Management: Stores fictional client information and associates each client with an individual investment portfolio. 
- Portfolio Tracking: Tracks each client’s available cash, stock holdings, average purchase prices, and total portfolio value.
- Stock Market Data: Retrieves current stock prices, company information, bid and ask prices, latest trade information, and historical daily prices from the Alpaca Stocks API.
- Simulated Trading: Allows the player to purchase and sell stocks using each client’s simulated cash balance.
- Transaction History: Records stock purchases, stock sales, deposits, and withdrawals for each client portfolio.
- Portfolio Calculations: Calculates the current value, profit or loss, and percentage return of each client’s portfolio.
- Data Storage: Stores client, portfolio, stock, and transaction information in JSON files.

> A complete list of planned features is outlined in user_stories.md.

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
