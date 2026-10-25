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

Briefly describe any significant changes made during development and why they were necessary. This might include things like:
- new methods or attributes
- stories that were not completed or assigned due to workload or time constraints
- changed class structure (moving a method to a different class)

Team member: 
Revision: 

Briefly describe any significant changes made during development and why they were necessary. This might include things like:
    Something that I came across was the fact that we stored Porfolio 2 matching Porfolio objects between MasterPortfolio and Client. While this wasn't a big problem, it was something I had to address by bringing buy and sell orders up to Broker, allowing for the inital buys and sells to all go through it so Broker could go call the functions for the 2 matching Porfolio objects. This way Portfolios between these classes won't fall out of sync.
Team member: Cameron Jones
Revision: added 'master' functions to Broker