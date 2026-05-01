# Binance Futures Testnet Trading Bot

A clean Python CLI application to place **MARKET** and **LIMIT** orders on **Binance USDT-M Futures Testnet**.

This project was built for the Python Developer application task. It includes:

- Market and Limit order placement
- BUY and SELL sides
- CLI input validation
- Separate client, service, validation, logging, and CLI layers
- File-based logging for requests, responses, and errors
- Clear terminal output using Rich tables
- Sample log files for one MARKET and one LIMIT order

> Task base URL requirement: `https://testnet.binancefuture.com`  
> Note: Binance's official documentation may also mention `https://demo-fapi.binance.com` for newer futures testnet endpoints. This app follows the task PDF by default, but you can override the base URL with `BINANCE_BASE_URL` or `--base-url`.

---

## Project Structure

```text
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py              # Binance REST API wrapper
│   ├── orders.py              # Order placement service
│   ├── validators.py          # CLI input validation
│   ├── logging_config.py      # Log file setup
│   ├── exceptions.py          # Custom exceptions
│   └── cli.py                 # CLI entry point
├── logs/
│   ├── sample_market_order.log
│   └── sample_limit_order.log
├── .env.example
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

---

## Setup Steps

### 1. Create Binance Futures Testnet Account

1. Open Binance Futures Testnet/Demo Trading.
2. Register or log in.
3. Create API credentials.
4. Keep the API secret safe. Do not commit it to GitHub.

### 2. Clone Repository

```bash
git clone <your-github-repo-url>
cd binance_futures_trading_bot
```

### 3. Create Virtual Environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Requirements

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy `.env.example` to `.env`:

```bash
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

---

## How to Run

### MARKET BUY Example

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### MARKET SELL Example

```bash
python main.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### LIMIT BUY Example

```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000
```

### LIMIT SELL Example

```bash
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

### Override Base URL

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --base-url https://demo-fapi.binance.com
```

---

## CLI Arguments

| Argument | Required | Example | Description |
|---|---:|---|---|
| `--symbol` | Yes | `BTCUSDT` | USDT-M futures symbol |
| `--side` | Yes | `BUY` / `SELL` | Order side |
| `--type` | Yes | `MARKET` / `LIMIT` | Order type |
| `--quantity` | Yes | `0.001` | Order quantity |
| `--price` | Only LIMIT | `65000` | Limit price |
| `--time-in-force` | No | `GTC` | Default is `GTC` |
| `--base-url` | No | URL | Override API base URL |
| `--debug` | No | flag | Show detailed console logs |

---

## Output

The app prints:

1. Order request summary
2. Order response details
3. Success/failure message
4. Log file location

Important response fields shown:

- `orderId`
- `status`
- `executedQty`
- `avgPrice`
- `symbol`
- `side`
- `type`

---

## Logging

Runtime logs are written to:

```text
logs/trading_bot.log
```

Sample logs are included:

```text
logs/sample_market_order.log
logs/sample_limit_order.log
```

Logs include:

- Validated order request
- API request method, endpoint, and safe params
- API response status and body
- Validation/API/network errors

The HMAC signature is not logged.

---

## Error Handling

The app handles:

- Missing API keys
- Invalid symbol
- Invalid side
- Invalid order type
- Missing LIMIT price
- Negative or zero quantity/price
- Binance API errors
- Network failures and timeouts

---

## Assumptions

- The app is designed only for Binance USDT-M Futures Testnet.
- The API key has permission for Futures Testnet/Demo trading.
- Quantity and price precision must be valid for the selected symbol. If Binance rejects precision, the API error is displayed clearly.
- The project intentionally avoids storing secrets in source code.

---

## GitHub Submission Checklist

Before submitting:

- [ ] Add your real successful MARKET order log to `logs/`
- [ ] Add your real successful LIMIT order log to `logs/`
- [ ] Remove `.env` from Git tracking if accidentally added
- [ ] Push source code, README, requirements, and logs to public GitHub repo
- [ ] Submit the GitHub repo link in the Google Form, not by email

---

## Example Git Commands

```bash
git init
git add .
git commit -m "Initial Binance Futures Testnet trading bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/binance-futures-trading-bot.git
git push -u origin main
```
