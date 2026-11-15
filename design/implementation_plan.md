# Iteration Report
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

Team member: Kedrick Gilliam
Revision: Implemented DataManager in this iteration for auto-save and auto-load. It saves and loads the game as JSON files in data/saves/. DataManager uses the Broker instead of being a Broker attribute, so data_manager stays removed from Broker.


Team member: Kedrick Gilliam
Revision: Added the SaveInfo and LoadReport classes to DataManager. SaveInfo summarizes a save for the save list, and LoadReport keeps each portfolio's value from when it was saved so it can be compared with today's prices.


Team member: Kedrick Gilliam
Revision: Added to_dict() to Client, Portfolio, and Transaction for saving. Client and Transaction can now take a saved account_created, transaction_id, and timestamp, and Portfolio.restore() puts back saved data without recording new transactions.


Team member: Kedrick Gilliam
Revision: Added load_state() and revalue_portfolios() to Broker, can_value() to Portfolio, clear() to MasterPortfolio, and add_stock() to Stock_Market so a loaded game is updated to the current market prices.


Team member: Kade DeBord
Revision: Changed get_stock() in Stock_Market to return None for an unknown ticker instead of raising an error.


Team member: Kedrick Gilliam
Revision: Moved the watchlist functions into the Broker class as add_to_watchlist(), remove_from_watchlist(), and get_watchlist(), with a watchlist attribute. They were outside the class and used input() and print(), which do not work with the frontend screens. The watchlist is also saved with the game.


Team member: Kedrick Gilliam
Revision: Split get_health_status() out of get_health_summary() in Portfolio and added get_health(), which returns the numbers for the Portfolio Health screen. Added get_portfolio_health() to Broker.


Team member: Kedrick Gilliam
Revision: Added the DIVIDEND transaction type, pay_dividend() to Portfolio and Broker, and _get_dividends() to Portfolio. Each payout is the dividend per share times the shares owned, added to the portfolio's cash.


Team member: Kedrick Gilliam
Revision: Added get_price_history(ticker, days) to Stock_Market for price timeframes instead of the planned load_history() and get_history(days). It gets the daily closes for 1 week, 1 month, 3 months, or 1 year when the player picks one.


Team member: Kedrick Gilliam
Revision: Added remove_note() to Portfolio and add_note() and remove_note() to Broker. The frontend adds the date and time to each note.


Team member: Kedrick Gilliam
Revision: Added delete_client() and delete_portfolio() to Broker, remove_portfolio() to Client and MasterPortfolio. Deleting a client also deletes their portfolios.


Team member: Kedrick Gilliam
Revision: Fixed the Display Stock screen showing a stock's change and chart price in green when the stock was down for the day.


Team member: Kedrick Gilliam
Revision: Fixed transaction.py, which had been pasted into itself twice during a merge and stopped the program from starting.


Team member: Kedrick Gilliam
Revision: Updated the class diagram to match the code. Removed sector, search(), get_price(), update_quote(), set_history(), matches(), and get_all_transactions(), which were not implemented, and changed Client to Portfolio to 0..* because a client can have no portfolios.

