# binance-futures-testnet-bot
“Simplified Binance Futures Testnet trading bot using REST API and basic strategy (Python).”
# Binance Futures Testnet Bot (Python)

This is a simplified trading bot for Binance Futures Testnet.  
It uses the REST API to fetch prices, balances, and execute mock trades.

### Features
- Connects to Binance Futures Testnet
- Fetches account balance + latest price
- Implements basic trading strategy:
  - Buy if price drops by 1%
  - Sell if price rises by 1%
- Places small test orders
- Written in Python using `python-binance`

### How to Run
1. Clone the repo:
   ```bash
   git clone https://github.com/YOUR_USERNAME/binance-futures-testnet-bot.git
   cd binance-futures-testnet-bot

