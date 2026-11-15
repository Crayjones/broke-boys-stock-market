import os
import time
import threading

from dotenv import load_dotenv

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from alpaca.trading.client import TradingClient
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import  StockBarsRequest, StockSnapshotRequest
from alpaca.data import TimeFrame, DataFeed
from .Stock import Stock

class Stock_Market():
    def __init__(self):
        ### Load environment vars
        load_dotenv()

        ### Get vars
        self.api_key = os.getenv("API_KEY")
        self.secret_key = os.getenv("SECRET_KEY")

        self.trading_Client = TradingClient(self.api_key, self.secret_key, paper = True)
        self.client = StockHistoricalDataClient(self.api_key, self.secret_key)

        self.stocks = {ticker: Stock(ticker = ticker) for ticker in ["AMZN", "WMT", "UNH", "AAPL", "GOOGL", "CVS", "BRK.B", "MCK", "XOM", "COR", "CVX", "COST", "MSFT", "CAH", "CI", "TGT", "HD", "F", "GM", "ELV", "KR", "META", "VZ", "CNC", "T", "MARA", "JPM", "VLO", "PRU", "WBA", "PSX", "GS", "MS", "MET", "CMCSA", "PFE", "DIS", "BA", "BAC", "KO", "PEP", "NKE", "INTC", "CSCO", "MCD", "ORCL", "DELL", "LOW", "PG"]}

        for ticker in self.stocks:
            asset = self.trading_Client.get_asset(ticker)
            self.stocks[ticker].company_Name = asset.name

        threading.Thread(target=self.start_updates, daemon=True).start()

    def start_updates(self):
        while True:
            try:
                self.update_all_stocks()
            except Exception:
                pass
            time.sleep(5)

    def get_stock(self, ticker):
        return self.stocks.get(ticker, None)

    def add_stock(self, ticker):
        if ticker in self.stocks:
            return self.stocks[ticker]
        stock = Stock(ticker=ticker)
        try:
            stock.company_Name = self.trading_Client.get_asset(ticker).name
        except Exception:
            stock.company_Name = ticker
        self.stocks[ticker] = stock
        return stock

    def update_all_stocks(self):
        tickers = list(self.stocks.keys())

        if not tickers:
            return []

        end_date = datetime.now(ZoneInfo("America/Chicago"))
        start_date = end_date - timedelta(days=30)

        ### Get the latest market data for all stocks in one request
        snapshots = self.client.get_stock_snapshot(
            StockSnapshotRequest(
                symbol_or_symbols=tickers,
                feed=DataFeed.IEX
            )
        )

        ### Get historical daily bars for price history
        bars = self.client.get_stock_bars(
            StockBarsRequest(
                symbol_or_symbols=tickers,
                timeframe=TimeFrame.Day,
                start=start_date,
                end=end_date,
                feed=DataFeed.IEX
            )
        )

        df_all = bars.df

        history_symbols = (
            set(df_all.index.get_level_values("symbol"))
            if not df_all.empty else set()
        )

        ### Update each existing Stock instance
        ### list() so a ticker added by add_stock mid-update can't break the loop
        for ticker, stock in list(self.stocks.items()):
            snapshot = snapshots.get(ticker)

            ### Historical daily prices
            ticker_df = None

            if ticker in history_symbols:
                ticker_df = df_all.loc[ticker].sort_index()

                stock.price_History = (
                    ticker_df["close"].astype(float).tolist()
                )

            if snapshot is None:
                continue

            quote = snapshot.latest_quote
            trade = snapshot.latest_trade
            minute_bar = snapshot.minute_bar
            daily_bar = snapshot.daily_bar

            ### Latest bid and ask prices
            if quote is not None:
                stock.bid_Price = quote.bid_price
                stock.ask_Price = quote.ask_price

            ### Latest traded price, with bar fallbacks
            if trade is not None and trade.price > 0:
                stock.latest_Price = trade.price
            elif minute_bar is not None:
                stock.latest_Price = minute_bar.close
            elif daily_bar is not None:
                stock.latest_Price = daily_bar.close

            ### Daily high and low
            if daily_bar is not None:
                stock.day_Low = daily_bar.low
                stock.day_High = daily_bar.high

            elif ticker_df is not None and not ticker_df.empty:
                latest_day = ticker_df.iloc[-1]
                stock.day_Low = latest_day["low"]
                stock.day_High = latest_day["high"]

            stock.currency = "USD"

        ### Return Stock object
        return self.stocks

    def get_all_stocks(self):
        return list(self.stocks.values())

    def get_price_history(self, ticker, days):
        end_date = datetime.now(ZoneInfo("America/Chicago"))
        start_date = end_date - timedelta(days=days)

        bars = self.client.get_stock_bars(
            StockBarsRequest(
                symbol_or_symbols=ticker,
                timeframe=TimeFrame.Day,
                start=start_date,
                end=end_date,
                feed=DataFeed.IEX
            )
        )

        df = bars.df
        if df.empty:
            return [], []

        df = df.loc[ticker].sort_index()
        dates = [timestamp.date() for timestamp in df.index]
        closes = df["close"].astype(float).tolist()
        return dates, closes