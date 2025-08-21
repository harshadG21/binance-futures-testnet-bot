from binance.client import Client
from binance.enums import SIDE_BUY,SIDE_SELL,ORDER_TYPE_MARKET
from binance.exceptions import BinanceAPIException,BinanceOrderException

import time
import logging


API_KEY = "YOUR_TESTNET_API_KEY"
API_SECRET="YOUR_TESTNET_SECRET_KEY"
client=Client(API_KEY,API_SECRET,testnet=True)

SYMBOL="BTCUSDT"
TRADE_SIZE=0.001
POLL_INTERVAL=5

MAX_DAILY_LOSS=-50
MAX_OPEN_POSITIONS=1
STOP_TRADING=False

logging.basicConfig(
    filename="bot.log",
    level=logging.INFO,
    format="%(asctime)s-%(levelname)s-%(message)s"
)
logging.info("Bot started...")

def get_balance(asset="USDT"):
    try:
       balances=client.futures_account_balance()
       for b in balances:
           if b['asset'] == 'USDT':
               return float(b['balance'])
    except BinanceAPIException as e:
        logging.error(f"API error while fetching balance: {e}")
    return 0.0

def get_price(symbol=SYMBOL):
    try:
        ticker=client.futures_mark_price(symbol=SYMBOL)
        return float(ticker['markPrice'])
    except Exception as e:
        logging.error(f"Error fetching price:{e}")
        return None
    
def get_open_position():
    positions=client.futures_position_information(symbol=SYMBOL)
    open_pos=[p for p in positions if float(p["positionAmt"]) != 0.0]
    return open_pos

def place_order(side,qty,symbol="BTCUSDT"):
    try:
        order = client.features_create_order(
           symbol=SYMBOL,
           side=side,
           quantity=qty,
           type=ORDER_TYPE_MARKET
        )
        logging.info(f"Order PLaced:{side} {qty} {SYMBOL}")
        return order
    except (BinanceAPIException,BinanceOrderException) as e:
        logging.error(f"Order Failed:{e}")
        return None
    
def trading_loop():
    global STOP_TRADING
    entry_price = None
    balance_start=get_balance()

    while not STOP_TRADING:
        time.sleep(POLL_INTERVAL)

        balance_now=get_balance()
        daily_pnl=balance_now-balance_start
        if daily_pnl <= MAX_DAILY_LOSS:
            logging.warning("Max daily loss hit.Stop Trading.")
            STOP_TRADING=True
            break

        price=get_price()
        if not price:
            continue

        open_positions=get_open_position()
        if len(open_positions)>=MAX_OPEN_POSITIONS:
            logging.info("Position already open. Skipping new trade.")
            continue

        if entry_price is None:
            entry_price=price
            logging.info(f"Entry price anchored at {entry_price}")

        drop_threshold=entry_price *0.99
        rise_threshold=entry_price*1.01

        if price <=drop_threshold:
            logging.info(f"Price dropped 1% -> BUY Triggered at {price}")
            place_order(SIDE_BUY,TRADE_SIZE)
            entry_price=price

        elif price >= rise_threshold:
            logging.info(f"Price rose 1% -> sell Trigged nat {price}")
            place_order(SIDE_SELL,TRADE_SIZE)
            entry_price = price

if __name__ == "__main__":
    try:
        trading_loop()
    except KeyboardInterrupt:
        logging.warning("Bot stopped manually")
    except Exception as e:
        logging.error(f"Unexcepted Error:{e}")