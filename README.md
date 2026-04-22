# PrimeTrade.AI - Binance Futures Trading Bot

A production-quality Python trading bot and Bloomberg-styled Web Dashboard for the Binance Futures Testnet (USDT-M). Built with FastAPI, Typer, and vanilla design principles.

## Features
- **Binance REST Implementation**: Secure HMAC SHA256 API signature logic cleanly decoupled from application commands.
- **Robust Validation Guardrails**: Fails gracefully on bad symbol formats, invalid trade types, and notional bounds limits before ever pinging the exchange.
- **Rich Terminal Interface (CLI)**: Utilizes Typer and Rich to deliver beautiful order execution summaries straight to your terminal.
- **Trading Web Dashboard**: Full-fledged dark-mode web application exposing an immersive real-time polling interface natively tracking system logs.

## Quickstart

### 1. Installation
Ensure you have Python 3.8+ installed.

```bash
git clone https://github.com/Suhani2716/PrimeTrade.AI.git
cd PrimeTrade.AI
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration
Create a `.env` file in the root directory. You will need a Binance Futures Testnet account to generate these keys.
```env
BINANCE_API_KEY=your_testnet_api_key (This the key i got : ER9PUKoj4FnNu3mGHtwzYdiikMakWgcdXM7zvHafmJZYi0GrZDUrEtW8rIsLzmNH) 
BINANCE_API_SECRET=your_testnet_api_secret
```

### 3. Launching the Web Dashboard
Experience the core web-based terminal:
```bash
uvicorn server:app --reload --port 8000
```
Open [http://localhost:8000](http://localhost:8000) in your browser.

### 4. Running the CLI Tool
Prefer the terminal? The Typer CLI operates seamlessly alongside the web view.

**Market Buy:**
```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --qty 0.005
```

**Limit Sell (Taking Profit):**
```bash
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --qty 0.01 --price 85000.00
```

## System Architecture
```
PrimeTrade.AI/
├── bot/
│   ├── client.py             # HTTP client integrating httpx and API signing natively
│   ├── logging_config.py     # Unified rotating handler structure
│   ├── orders.py             # Order execution flow
│   └── validators.py         # Type and notional logic guard checks
├── static/
│   └── dashboard.html        # Vanilla JS & CSS trading terminal interface
├── server.py                 # FastAPI routing application
├── cli.py                    # Typer command line implementation 
└── requirements.txt          # Defined external integrations
```

---
*Built for speed, reliability, and precision on the Binance Futures Testnet.*
