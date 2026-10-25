# Iteration Report
## Debugging Meeting

- **Day:** Tuesday
- **Time:** 6 PM - 8 PM
- **Location:** Virtual

## Implementation Plan
List each of the functions that will need to be developed to complete the Must Have user stories. Each method should have a single assigned teammate.

Using [Github Projects/Issues](https://github.com/orgs/tntechcsc/projects/36/views/7?groupedBy%5BcolumnId%5D=Assignees)

![Picture of github Projects](../assets/Project%20Board.png)

## Revisions

Team member: Kade DeBord<br>
Revision: Did not include the method updateQuote() in the Stock class because it was moved to Stock_Market class


Team member: Kade DeBord<br>
Revision: Added getters to the Stock class to pull individual data if needed


Team member: Kade DeBord<br>
Revision: Added setters to the Stock class to set individual data if needed


Team member: Kade DeBord<br>
Revision: Removed the Sector attribute because Alpaca API doesn’t provide that information


Team member: Kade DeBord<br>
Revision: Did not use the get_Price() from the Stock_Market class and moved it to the Stock class


Team member: Kade DeBord<br>
Revision: refresh prices was renamed to update_all_stocks


Team member: Kedrick Gilliam<br>
Revision: Removed data_manager because it had no use case in the backend.


Team member: Kedrick Gilliam<br>
Revision: Rename add_client to create_client to better support the backend overall.


Team member: Kedrick Gilliam<br>
Revision: Added get_profolios and find_profolio to work with stocks backend


Team member: Kedrick Gilliam<br>
Revision: Updated clients: list<Clients> to clients: dict<string, Clients> 


Team member: Cameron Jones<br>
Revision: Moved buy and sell orders to the Broker class to keep matching Portfolio objects in MasterPortfolio and Client synchronized.



Team member: Cameron Jones<br>
Revision: Removed open_portfolio(client_id) to account for users having multiple portfolios, portfolios are accessible through find_portfolio which finds using portfolio_id. Also accessible through the portfolio’s parent client objects.


Team member: Cameron Jones<br>
Revision: Remove get_all_transactions from MasterPortfolio as this is accessible through the TransactionsLog class. 


Team member: Cameron Jones<br>
Revision: In Broker Attributes, made clients a dict to make client objects accessible through their client_id, so it can be used as a key.


Team member: Cameron Jones<br>
Revision: Did not implement DataManager in this iteration, as it would not fit in the time constraints, due to many objects being created in their right location and right attributes. Will be added in a later iteration.


Team member: Kedrick Gilliam<br>
Revision: Updated multiple variables throughout backend users due to merge conflicts with stock backend. Renaming and/or removing


Team member: Kedrick Gilliam<br>
Revision: Updated getters in masterprofolio . py and portfolios due to errors with stock backend merge, after using test cases.
