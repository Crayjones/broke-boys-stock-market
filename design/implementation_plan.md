# Iteration 3 Report
## Debugging Meeting

- **Day:** Tuesday
- **Time:** 6 PM - 8 PM
- **Location:** Virtual

## Implementation Plan
List each of the functions that will need to be developed to complete the Must Have user stories. Each method should have a single assigned teammate.

| Completed | Class | Method | Assigned To | Purpose |
|---|---|---|---|---|
| Completed | Broker | create_client(name, email) | Cameron | adds a new client with the next free ID (planned as add_client) |
| Completed | Broker | get_clients() | Cameron | returns every client |
| Completed | Broker | find_client(client_id) | Cameron | looks up one client by ID |
| Removed | Broker | open_portfolio(client_id) | Cameron | replaced by create_portfolio() and find_portfolio(), since a client can have several portfolios |
| Completed | Broker | deposit(portfolio_id, amount) | Cameron | adds cash to a portfolio and records a DEPOSIT |
| Completed | Broker | buy(), sell() | Cameron | places trades through the Broker so Client and MasterPortfolio stay in sync |
| Moved to Iteration 4 | Broker | save_game() | Kedrick | saving did not fit this iteration; DataManager added it in Iteration 4 |
| Completed | MasterPortfolio | whole class | Kedrick | holds every portfolio for combined totals |
| Completed | Client | whole class | Kedrick | stores a client's details and their portfolios |
| Completed | Stock_Market | whole class | Kade | loads stock prices from the Alpaca API |
| Completed | Portfolio | whole class | Kedrick | tracks cash and holdings and handles deposits, withdrawals, buys, and sells |
| Completed | Stock | whole class | Kade | holds one stock's prices and price history |
| Completed | TransactionLog | whole class | Kedrick | keeps a portfolio's list of transactions |
| Completed | Transaction | whole class | Kedrick | records one deposit, withdrawal, buy, or sell |

## Revisions

Team member: Kade DeBord<br>
Revision: Did not include the method updateQuote() in the Stock class because it was moved to Stock_Market class.


Team member: Kade DeBord<br>
Revision: Added getters to the Stock class to pull individual data if needed.


Team member: Kade DeBord<br>
Revision: Added setters to the Stock class to set individual data if needed.


Team member: Kade DeBord<br>
Revision: Removed the Sector attribute because Alpaca API doesn’t provide that information.


Team member: Kade DeBord<br>
Revision: Did not use the get_Price() from the Stock_Market class and moved it to the Stock class.


Team member: Kade DeBord<br>
Revision: Renamed refresh_prices() to update_all_stocks().


Team member: Kedrick Gilliam<br>
Revision: Removed data_manager because it had no use case in the backend.


Team member: Kedrick Gilliam<br>
Revision: Renamed add_client to create_client to better support the backend overall.


Team member: Kedrick Gilliam<br>
Revision: Added get_portfolios() and find_portfolio() to work with the stocks backend.


Team member: Kedrick Gilliam<br>
Revision: Updated clients: list<Client> to clients: dict<string, Client>.


Team member: Cameron Jones<br>
Revision: Moved buy and sell orders to the Broker class to keep matching Portfolio objects in MasterPortfolio and Client synchronized.


Team member: Cameron Jones<br>
Revision: Removed open_portfolio(client_id) to account for users having multiple portfolios, portfolios are accessible through find_portfolio which finds using portfolio_id. Also accessible through the portfolio’s parent client objects.


Team member: Cameron Jones<br>
Revision: Removed get_all_transactions from MasterPortfolio, as this is accessible through the TransactionLog class.


Team member: Cameron Jones<br>
Revision: In Broker Attributes, made clients a dict to make client objects accessible through their client_id, so it can be used as a key.


Team member: Cameron Jones<br>
Revision: Did not implement DataManager in this iteration, as it would not fit in the time constraints, due to many objects being created in their right location and right attributes. Will be added in a later iteration.


Team member: Kedrick Gilliam<br>
Revision: Updated multiple variables throughout the users backend because of merge conflicts with the stock backend, renaming or removing them as needed.


Team member: Kedrick Gilliam<br>
Revision: Updated getters in master_portfolio.py and portfolio.py because of errors from the stock backend merge, found after running test cases.


---

# Iteration 4 Report
## Debugging Meeting

- **Day:** Thursday
- **Time:** 5 PM - 7 PM
- **Location:** Virtual

## Implementation Plan
List each of the functions that will need to be developed to complete the Must Have user stories. Each method should have a single assigned teammate.

| Completed | Class | Method | Assigned To | Purpose |
|---|---|---|---|---|
| Completed | DataManager | normalize_name | Kedrick | format save names to fit parameters |
| Completed | DataManager | exists | Kedrick | make sure save file exists |
| Completed | DataManager | list_saves(): list<SaveInfo> | Kedrick | list the saves |
| Completed | DataManager | save(broker, name, description, overwrite): SaveInfo | Kedrick | Save data to the save file |
| Completed | DataManager | autosave(broker) | Kedrick | starts the autosaves |
| Completed | DataManager | load(broker, name): LoadReport | Kedrick | load save from a file |
| Completed | DataManager | load_latest(broker) | Kedrick | finds the latest save and load |
| Completed | DataManager | delete(name) | Kedrick | delete a save |
| Completed | SaveInfo | getters | Kedrick | gets things |
| Completed | LoadReport | get_saved_value | Kedrick | gets the saved values from portfolio |
| Completed | LoadReport | get_saved_total | Kedrick | gets the saved total of all values |
| Completed | Broker | add_to_watchlist |Kade | Add stock to the broker watchlist |
| Completed | Broker | remove_from_watchlist | Kade | Remove a stock from the broker watchlist |
| Completed | Broker | get_watchlist | Kade | prints the watchlist to the screen |
| Completed | Broker | pay_dividend(ticker, amount_per_share) | Kedrick | pays a dividend to every portfolio that owns the stock (dividend per share x shares owned) and returns the dividend transactions |
| Completed | Broker | get_portfolio_health | Kedrick | finds the portfolio and returns its health summary, or None if its stock prices haven't arrived yet |
| Completed | Broker | add_note | Kedrick | add a note to a client portfolio for the broker |
| Completed | Broker | remove_note | Kedrick | remove a note from the client portfolio |
| Completed | Broker | load_state(clients, portfolios, watchlist) | Kedrick | load the state from the save file |
| Completed | Broker | revalue_portfolios | Kedrick | update the stocks in the clients portfolio after loading a save |
| Completed | Portfolio | can_value(market): bool | Kedrick | checks if stock existed within ranges (Week, Month, Year)|
| Completed | Portfolio | get_health_status(percent): string | Kedrick | returns Strong, Stable, Weak, or Critical based on the portfolio's percent return |
| Completed | Portfolio | get_health(market): dict | Kedrick | gathers the health summary numbers (value, cash, profit/loss, dividends, largest holding, change today) for the Portfolio Health screen |
| Completed | Portfolio | remove_note(index) | Kedrick | removes a note from the portfolio by its position in the list |
| Completed | Portfolio | can_value(market): bool | Kedrick | checks that every stock in the portfolio has a current price so its value can be calculated |
| Completed | Portfolio | to_dict(): dict | Kedrick | turns the portfolio's cash, holdings, average prices, and notes into a dictionary for the save file |
| Completed | Portfolio | restore(...) | Kedrick | puts back a saved portfolio's cash, holdings, notes, and transactions without recording new transactions |
| Completed | Client | remove_portfolio(portfolio_id) | Kedrick | removes a portfolio from the client's list when it is deleted |
| Completed | Client | to_dict() | Kedrick | turns the client's name, email, and account creation date into a dictionary for the save file |
| Completed | Client | getters | Kedrick | return the client's ID, name, email, and account creation date |
| Completed | Transaction | to_dict() | Kedrick | turns the transaction's ID, type, ticker, shares, price, total, and timestamp into a dictionary for the save file |

## Revisions

Team member: Kedrick Gilliam<br>
Revision: Implemented DataManager in this iteration for auto-save and auto-load. It saves and loads the game as JSON files in data/saves/. DataManager uses the Broker instead of being a Broker attribute, so data_manager stays removed from Broker.


Team member: Kedrick Gilliam<br>
Revision: Added the SaveInfo and LoadReport classes to DataManager. SaveInfo summarizes a save for the save list, and LoadReport keeps each portfolio's value from when it was saved so it can be compared with today's prices.


Team member: Kedrick Gilliam<br>
Revision: Added to_dict() to Client, Portfolio, and Transaction for saving. Client and Transaction can now take a saved account_created, transaction_id, and timestamp, and Portfolio.restore() puts back saved data without recording new transactions.


Team member: Kedrick Gilliam<br>
Revision: Added load_state() and revalue_portfolios() to Broker, can_value() to Portfolio, clear() to MasterPortfolio, and add_stock() to Stock_Market so a loaded game is updated to the current market prices.


Team member: Kade DeBord<br>
Revision: Changed get_stock() in Stock_Market to return None for an unknown ticker instead of raising an error.


Team member: Kedrick Gilliam<br>
Revision: Moved the watchlist functions into the Broker class as add_to_watchlist(), remove_from_watchlist(), and get_watchlist(), with a watchlist attribute. They were outside the class and used input() and print(), which do not work with the frontend screens. The watchlist is also saved with the game.


Team member: Kedrick Gilliam<br>
Revision: Split get_health_status() out of get_health_summary() in Portfolio and added get_health(), which returns the numbers for the Portfolio Health screen. Added get_portfolio_health() to Broker.


Team member: Kedrick Gilliam<br>
Revision: Added the DIVIDEND transaction type, pay_dividend() to Portfolio and Broker, and _get_dividends() to Portfolio. Each payout is the dividend per share times the shares owned, added to the portfolio's cash.


Team member: Kedrick Gilliam<br>
Revision: Added get_price_history(ticker, days) to Stock_Market for price timeframes instead of the planned load_history() and get_history(days). It gets the daily closes for 1 week, 1 month, 3 months, or 1 year when the player picks one.


Team member: Kedrick Gilliam<br>
Revision: Added remove_note() to Portfolio and add_note() and remove_note() to Broker. The frontend adds the date and time to each note.


Team member: Kedrick Gilliam<br>
Revision: Added delete_client() and delete_portfolio() to Broker, remove_portfolio() to Client and MasterPortfolio. Deleting a client also deletes their portfolios.


Team member: Kedrick Gilliam<br>
Revision: Fixed the Display Stock screen showing a stock's change and chart price in green when the stock was down for the day.


Team member: Kedrick Gilliam<br>
Revision: Fixed transaction.py, which had been pasted into itself twice during a merge and stopped the program from starting.


Team member: Kedrick Gilliam<br>
Revision: Updated the class diagram to match the code. Removed sector, search(), get_price(), update_quote(), set_history(), matches(), and get_all_transactions(), which were not implemented, and changed Client to Portfolio to 0..* because a client can have no portfolios.


---

# Iteration 5 Report
## Debugging Meeting

- **Day:** Tuesday
- **Time:** 6 PM - 8 PM
- **Location:** Virtual

## Implementation Plan
List the tasks your team plans to complete this iteration, including coding, bug fixes, documentation updates, and presentation preparation.

| Completed | Class | Method | Assigned To | Purpose |
|---|---|---|---|---|
| Completed | Transaction | VALID_TYPES | Kedrick | removed the DIVIDEND transaction type |
| Completed | Portfolio | pay_dividend() | Kedrick | removed dividend payouts from portfolios |
| Completed | Portfolio | _get_dividends() | Kedrick | removed the dividend total used by the health screen |
| Completed | Portfolio | get_health(market): dict | Kedrick | removed dividends and calculates the portfolio value once instead of three times |
| Completed | Portfolio | _total_of(transaction_type) | Kedrick | adds up all transactions of one type for get_net_contributions() |
| Completed | Broker | pay_dividend() | Kedrick | removed paying a dividend to every portfolio that owns a stock |
| Completed | Broker | _require_client(), _require_portfolio() | Kedrick | finds a client or portfolio or raises an error, instead of repeating the check in every method |
| Completed | Broker | _require_tradeable_stock(ticker) | Kedrick | checks that a stock exists and has a price before buying or selling |
| Completed | Broker | _next_id(prefix, is_taken) | Kedrick | creates the next free client or portfolio ID (C001, P001, ...) |
| Completed | data_manager | portfolio_from_dict() | Kedrick | skips old DIVIDEND records so saves made before the change still load |
| Completed | Stock_Market | _daily_bars(symbols, days) | Kedrick | downloads daily prices in one place instead of two |
| Completed | Stock_Market | TRACKED_TICKERS | Kedrick | moved the list of tracked stocks into a constant |
| Completed | Stock | get_history() | Kedrick | removed an unused method that printed to the terminal |
| Completed | CommandProcessor | cmd_paydiv() | Kedrick | removed the PAYDIV command |
| Completed | BrokerAdapter | pay_dividend(), holders_of() | Kedrick | removed the frontend's dividend methods |
| Completed | StockMenu | OPTIONS | Kedrick | removed option 7 = Pay dividend |
| Completed | HealthScreen | compose() | Kedrick | removed the Dividends received line |
| Completed | main.py, .env |  | Cameron | moved main.py and .env to the project root so the program is simpler to start |
| Completed | Stock_Market | ticker list | Cameron | reads the list of tickers from .env so it is easy to change |
| Completed | requirements.txt |  | Kedrick | changed dotenv to python-dotenv |
| Completed | README.md |  | Kedrick | rewrote the README and added the logo at the top |
| Completed | user_stories.md |  | Kedrick | removed user story 18 (Dividends) |
| Completed | Presentation |  | All | prepared the final presentation |

## Revisions

Team member: Kedrick Gilliam<br>
Revision: Removed user story 18 (Dividends) from the project, along with the PAYDIV command, the Pay dividend option, and the Dividends received line on the health screen.


Team member: Kedrick Gilliam<br>
Revision: Removed the DIVIDEND transaction type from the Transaction class.


Team member: Kedrick Gilliam<br>
Revision: Removed pay_dividend() and _get_dividends() from the Portfolio class and pay_dividend() from the Broker class.


Team member: Kedrick Gilliam<br>
Revision: Old saves skip their dividend records when loading so they don't break, and the cash from those dividends stays in the portfolio.


Team member: Kedrick Gilliam<br>
Revision: Added _require_client(), _require_portfolio(), _require_tradeable_stock(), and _next_id() to the Broker class to replace checks that were repeated in every method.


Team member: Kedrick Gilliam<br>
Revision: get_health() now calculates the portfolio value once instead of three times.


Team member: Kedrick Gilliam<br>
Revision: Moved the ticker list in Stock_Market into a TRACKED_TICKERS constant and added _daily_bars() so daily prices are downloaded in one place.


Team member: Kedrick Gilliam<br>
Revision: Removed get_history() from the Stock class because it was not used and printed to the terminal.


Team member: Kedrick Gilliam<br>
Revision: Changed dotenv to python-dotenv in requirements.txt because that is the correct package name.


Team member: Kedrick Gilliam<br>
Revision: Rewrote the README and added the logo at the top.


Team member: Cameron Jones<br>
Revision: Moved main.py and .env to the root project directory and changed the code that relied on them, to make it simpler for users to start.


Team member: Cameron Jones<br>
Revision: Added the ticker list to .env so it is easy to change which tickers a user wants.