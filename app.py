"""
Flask Stock Analysis API
Single-file project submission

This application provides four API endpoints:
1. Company Information Endpoint
2. Stock Market Data Endpoint
3. Historical Market Data Endpoint (POST)
4. Analytical Insights Endpoint

Data Source: Yahoo Finance (via yfinance library)

Requirements:
- flask
- yfinance
- pandas

Run:
python app.py
"""

from flask import Flask, request, jsonify
import yfinance as yf
import pandas as pd
from datetime import datetime

app = Flask(__name__)

# -----------------------------
# 1. Company Information Endpoint
# -----------------------------
@app.route('/company-info/<symbol>', methods=['GET'])
def company_info(symbol):
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        data = {
            "symbol": symbol.upper(),
            "company_name": info.get("longName"),
            "business_summary": info.get("longBusinessSummary"),
            "industry": info.get("industry"),
            "sector": info.get("sector"),
            "key_officers": [
                {
                    "name": officer.get("name"),
                    "title": officer.get("title")
                }
                for officer in info.get("companyOfficers", [])
            ]
        }
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 2. Stock Market Data Endpoint
# -----------------------------
@app.route('/stock-data/<symbol>', methods=['GET'])
def stock_data(symbol):
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        data = {
            "symbol": symbol.upper(),
            "market_state": info.get("marketState"),
            "current_price": info.get("currentPrice"),
            "previous_close": info.get("previousClose"),
            "price_change": None,
            "percentage_change": None,
            "day_high": info.get("dayHigh"),
            "day_low": info.get("dayLow")
        }

        if info.get("currentPrice") and info.get("previousClose"):
            change = info["currentPrice"] - info["previousClose"]
            data["price_change"] = round(change, 2)
            data["percentage_change"] = round((change / info["previousClose"]) * 100, 2)

        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 3. Historical Market Data Endpoint (POST)
# -----------------------------
@app.route('/historical-data', methods=['POST'])
def historical_data():
    try:
        payload = request.get_json()
        symbol = payload.get("symbol")
        start_date = payload.get("start_date")
        end_date = payload.get("end_date")

        if not all([symbol, start_date, end_date]):
            return jsonify({"error": "symbol, start_date, and end_date are required"}), 400

        df = yf.download(symbol, start=start_date, end=end_date)
        df.reset_index(inplace=True)

        data = df.to_dict(orient="records")
        return jsonify({
            "symbol": symbol.upper(),
            "start_date": start_date,
            "end_date": end_date,
            "records": data
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 4. Analytical Insights Endpoint
# -----------------------------
@app.route('/analysis', methods=['POST'])
def analytical_insights():
    try:
        payload = request.get_json()
        symbol = payload.get("symbol")
        start_date = payload.get("start_date")
        end_date = payload.get("end_date")

        df = yf.download(symbol, start=start_date, end=end_date)

        if df.empty:
            return jsonify({"error": "No data found for given range"}), 404

        df['Daily Return'] = df['Close'].pct_change()

        insights = {
            "symbol": symbol.upper(),
            "average_close_price": round(df['Close'].mean(), 2),
            "highest_price": round(df['High'].max(), 2),
            "lowest_price": round(df['Low'].min(), 2),
            "volatility": round(df['Daily Return'].std(), 4),
            "trend": "Uptrend" if df['Close'].iloc[-1] > df['Close'].iloc[0] else "Downtrend"
        }

        return jsonify(insights), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
