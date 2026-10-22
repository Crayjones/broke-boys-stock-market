class Stock:
    # Stock deffinition
    def __init__(self, ticker= None, company_Name= None, latest_Price= None, bid_Price= None, ask_Price= None, day_Low= None, day_High= None, currency="USD", price_History=None):
        self.ticker = ticker
        self.company_Name = company_Name
        self.latest_Price = latest_Price
        self.bid_Price = bid_Price
        self.ask_Price = ask_Price
        self.day_Low = day_Low
        self.day_High = day_High
        self.currency = currency
        self.price_History = price_History if price_History is not None else []

### Getter functions
    def get_ticker(self):
        return self.ticker

    def get_company_Name(self):
        return self.company_Name

    def get_latest_Price(self):
        return self.latest_Price

    def get_bid_Price(self):
        return self.bid_Price
    

    def get_ask_Price(self):
        return self.ask_Price

    def get_day_Low(self):
        return self.day_Low

    def get_day_High(self):
        return self.day_High

    def get_currency(self):
        return self.currency

    def get_price_History(self):
        return self.price_History

### Setter functions
    def set_ticker(self , ticker):
        self.ticker = ticker

    def set_company_Name(self, company_Name):
        self.company_Name = company_Name

    def set_latest_price(self, latest_Price):
       self.latest_Price = latest_Price

    def set_bid_Price(self, bid_Price):
        self.bid_Price = bid_Price

    def set_ask_Price(self, ask_Price):
        self.ask_Price = ask_Price

    def set_day_Low(self , day_Low):
        self.day_Low = day_Low

    def set_day_High(self, day_High):
        self.day_High = day_High

    def set_currency(self, currency):
        self.currency = currency

    def set_price_History(self, price_History):
        self.price_History = price_History

    ### daily price printing
    def get_history(self):
        print("Daily History\n")
        print(f"\t Daily High: {self.day_High}")
        print(f"\t Daily Low: {self.day_Low}")
        print(f"\t Price History: {self.price_History}")
        
### Output cleanings
    def __repr__(self):
       return (
            f"ticker={self.ticker}\n"
            f"\tcompany_Name={self.company_Name}\n"
            f"\tlatest_Price={self.latest_Price}\n"
            f"\tbid_Price={self.bid_Price}\n"
            f"\task_Price={self.ask_Price}\n"
            f"\tday_Low={self.day_Low}\n"
            f"\tday_High={self.day_High}\n"
            f"\tcurrency={self.currency}\n"
            f"\tprice_History={self.price_History}\n"   
        )