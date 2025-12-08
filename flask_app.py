import os
import sys
import json
import pandas as pd
import numpy as np
from flask import Flask, render_template, jsonify, request
from datetime import datetime
import threading
import subprocess
import traceback
import yfinance as yf

app = Flask(__name__)

# --- Configuration ---
DATA_DIR = '.'
ANALYSIS_FILE = 'wave_transition_analysis_results.csv'
PRICES_FILE = 'daily_prices.csv'
HISTORY_FILE = 'recommendation_history.csv'
DIVIDEND_FILE = 'dividend_opportunities.csv'

# Ticker Mapping (Simple fallback, ideally load from a file)
TICKER_TO_YAHOO_MAP = {}
# Load map if exists
if os.path.exists('ticker_to_yahoo_map.csv'):
    try:
        map_df = pd.read_csv('ticker_to_yahoo_map.csv', dtype=str)
        TICKER_TO_YAHOO_MAP = dict(zip(map_df['ticker'], map_df['yahoo_ticker']))
    except:
        pass

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/portfolio')
def get_portfolio_data():
    try:
        # Load Analysis Results
        if not os.path.exists(ANALYSIS_FILE):
            return jsonify({'error': 'Analysis file not found. Please run analysis first.'})

        df = pd.read_csv(ANALYSIS_FILE, dtype={'ticker': str})
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        # Load History for Return Calculation
        history_df = pd.DataFrame()
        if os.path.exists(HISTORY_FILE):
            history_df = pd.read_csv(HISTORY_FILE, dtype={'ticker': str})
            history_df['ticker'] = history_df['ticker'].apply(lambda x: str(x).zfill(6))

        # --- All Holdings (sorted by score) ---
        # Show all grades, not just S & A
        top_picks = df.copy()

        # Sort by Score
        top_picks = top_picks.sort_values('final_investment_score', ascending=False)

        top_holdings = []
        for _, row in top_picks.iterrows():
            # Calculate Return if in history
            rec_price = float(row['current_price']) # Default to current if not found
            if not history_df.empty:
                hist_row = history_df[history_df['ticker'] == row['ticker']]
                if not hist_row.empty:
                    rec_price = float(hist_row.iloc[-1]['current_price']) # Use last recommendation price

            cur_price = float(row['current_price'])
            return_pct = ((cur_price - rec_price) / rec_price * 100) if rec_price > 0 else 0.0

            top_holdings.append({
                'ticker': row['ticker'],
                'name': row['name'],
                'price': cur_price,
                'recommendation_price': rec_price,
                'return_pct': return_pct,
                'score': float(row['final_investment_score']),
                'grade': row['investment_grade'],
                'wave': row['wave_stage'],
                'sd_stage': row['supply_demand_stage'],
                'inst_trend': row.get('institutional_trend', 'N/A'),
                'ytd': float(row.get('price_change_20d', 0)) * 100 # Using 20d change as proxy
            })

        # --- Market Indices ---
        market_indices = []
        indices_map = {
            'KRW=X': 'USD/KRW',
            '^KS11': 'KOSPI',
            '^KQ11': 'KOSDAQ',
            '^IXIC': 'NASDAQ',
            '^GSPC': 'S&P 500',
            'DX-Y.NYB': 'Dollar Index'
        }

        try:
            tickers_list = list(indices_map.keys())
            idx_data = yf.download(tickers_list, period='5d', progress=False, threads=True)

            if not idx_data.empty:
                closes = idx_data['Close']
                for ticker, name in indices_map.items():
                    try:
                        if isinstance(closes, pd.DataFrame) and ticker in closes.columns:
                            series = closes[ticker].dropna()
                        elif isinstance(closes, pd.Series) and closes.name == ticker:
                            series = closes.dropna()
                        else:
                            continue

                        if len(series) >= 2:
                            current_val = series.iloc[-1]
                            prev_val = series.iloc[-2]
                            change = current_val - prev_val
                            change_pct = (change / prev_val) * 100

                            market_indices.append({
                                'name': name,
                                'price': f"{current_val:,.2f}",
                                'change': f"{change:,.2f}",
                                'change_pct': change_pct,
                                'color': 'red' if change >= 0 else 'blue'
                            })
                    except:
                        continue
        except Exception as e:
            print(f"Error fetching indices: {e}")

        # --- Style Box (Approximation) ---
        # ... (Simplified logic for brevity, can copy full logic if needed)
        style_box = {'large_growth': 20, 'large_core': 20, 'large_value': 10,
                     'mid_growth': 10, 'mid_core': 10, 'mid_value': 10,
                     'small_growth': 10, 'small_core': 5, 'small_value': 5}

        return jsonify({
            'market_indices': market_indices,
            'top_holdings': top_holdings,
            'style_box': style_box,
            'latest_date': datetime.now().strftime('%Y-%m-%d')
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/stock/<ticker>')
def get_stock_detail(ticker):
    ticker = str(ticker).zfill(6)
    try:
        # 1. Metrics from Analysis
        metrics = {}
        if os.path.exists(ANALYSIS_FILE):
            df = pd.read_csv(ANALYSIS_FILE, dtype={'ticker': str})
            df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))
            row = df[df['ticker'] == ticker]
            if not row.empty:
                r = row.iloc[0]
                metrics = {
                    'name': r['name'],
                    'score': float(r['final_investment_score']),
                    'grade': r['investment_grade'],
                    'wave_stage': r['wave_stage'],
                    'supply_demand': r['supply_demand_stage']
                }

        # 2. Price History (Fetch max data from yfinance for better range support)
        price_history = []
        try:
            yf_ticker = TICKER_TO_YAHOO_MAP.get(ticker, f"{ticker}.KS")
            stock = yf.Ticker(yf_ticker)

            # Try to fetch maximum available data
            hist = stock.history(period="max")

            # If max fails, try 5 years
            if hist.empty:
                hist = stock.history(period="5y")

            # If still empty, try alternative ticker suffix
            if hist.empty:
                yf_ticker_alt = f"{ticker}.KQ"
                stock = yf.Ticker(yf_ticker_alt)
                hist = stock.history(period="5y")

            if not hist.empty:
                hist = hist.reset_index()
                for _, row in hist.iterrows():
                    try:
                        date_val = row['Date']
                        # Handle timezone-aware datetime
                        if hasattr(date_val, 'strftime'):
                            date_str = date_val.strftime('%Y-%m-%d')
                        else:
                            date_str = str(date_val).split(' ')[0]

                        price_history.append({
                            'time': date_str,
                            'open': float(row['Open']) if not pd.isna(row['Open']) else 0,
                            'high': float(row['High']) if not pd.isna(row['High']) else 0,
                            'low': float(row['Low']) if not pd.isna(row['Low']) else 0,
                            'close': float(row['Close']) if not pd.isna(row['Close']) else 0,
                            'volume': int(row['Volume']) if not pd.isna(row['Volume']) else 0
                        })
                    except Exception as row_error:
                        print(f"Error processing row: {row_error}")
                        continue
            else:
                print(f"No data found for ticker {yf_ticker}")

        except Exception as e:
            print(f"Error fetching yfinance for {ticker}: {e}")
            traceback.print_exc()

        return jsonify({
            'metrics': metrics,
            'price_history': price_history
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/rsi-pullback')
def get_rsi_pullback():
    """Get RSI pullback opportunity stocks"""
    try:
        if not os.path.exists(ANALYSIS_FILE):
            return jsonify({'error': 'Analysis file not found. Please run analysis first.'})

        df = pd.read_csv(ANALYSIS_FILE, dtype={'ticker': str})
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        # Filter RSI pullback opportunities
        rsi_stocks = df[df['rsi_pullback_opportunity'] == True].copy()

        if rsi_stocks.empty:
            return jsonify({'stocks': []})

        # Sort by strength
        rsi_stocks = rsi_stocks.sort_values('rsi_pullback_strength', ascending=False)

        stocks_list = []
        for _, row in rsi_stocks.iterrows():
            stocks_list.append({
                'ticker': row['ticker'],
                'name': row['name'],
                'price': float(row['current_price']),
                'rsi': float(row['rsi']),
                'strength': int(row['rsi_pullback_strength']),
                'reason': row['rsi_pullback_reason'],
                'grade': row['investment_grade'],
                'ma60': float(row['ma60'])
            })

        return jsonify({'stocks': stocks_list})

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/volatility-breakout')
def get_volatility_breakout():
    """Get volatility breakout opportunity stocks"""
    try:
        if not os.path.exists(ANALYSIS_FILE):
            return jsonify({'error': 'Analysis file not found. Please run analysis first.'})

        df = pd.read_csv(ANALYSIS_FILE, dtype={'ticker': str})
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        # Filter volatility breakout opportunities
        vb_stocks = df[df['volatility_breakout'] == True].copy()

        if vb_stocks.empty:
            return jsonify({'stocks': []})

        # Sort by strength
        vb_stocks = vb_stocks.sort_values('vb_strength', ascending=False)

        stocks_list = []
        for _, row in vb_stocks.iterrows():
            stocks_list.append({
                'ticker': row['ticker'],
                'name': row['name'],
                'price': float(row['current_price']),
                'target': float(row['vb_target']),
                'strength': int(row['vb_strength']),
                'reason': row['vb_reason'],
                'grade': row['investment_grade'],
                'rsi': float(row['rsi'])
            })

        return jsonify({'stocks': stocks_list})

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/bollinger-squeeze')
def get_bollinger_squeeze():
    """Get Bollinger Squeeze opportunity stocks"""
    try:
        if not os.path.exists(ANALYSIS_FILE):
            return jsonify({'error': 'Analysis file not found. Please run analysis first.'})

        df = pd.read_csv(ANALYSIS_FILE, dtype={'ticker': str})
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        # Filter Bollinger Squeeze opportunities
        bb_stocks = df[df['bb_squeeze'] == True].copy()

        if bb_stocks.empty:
            return jsonify({'stocks': []})

        # Sort by strength
        bb_stocks = bb_stocks.sort_values('bb_squeeze_strength', ascending=False)

        stocks_list = []
        for _, row in bb_stocks.iterrows():
            stocks_list.append({
                'ticker': row['ticker'],
                'name': row['name'],
                'price': float(row['current_price']),
                'strength': int(row['bb_squeeze_strength']),
                'reason': row['bb_squeeze_reason'],
                'grade': row['investment_grade'],
                'rsi': float(row['rsi']),
                'mfi': float(row['mfi'])
            })

        return jsonify({'stocks': stocks_list})

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/mfi-divergence')
def get_mfi_divergence():
    """Get MFI Divergence opportunity stocks"""
    try:
        if not os.path.exists(ANALYSIS_FILE):
            return jsonify({'error': 'Analysis file not found. Please run analysis first.'})

        df = pd.read_csv(ANALYSIS_FILE, dtype={'ticker': str})
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        # Filter MFI Divergence opportunities
        mfi_stocks = df[df['mfi_divergence'] == True].copy()

        if mfi_stocks.empty:
            return jsonify({'stocks': []})

        # Sort by strength
        mfi_stocks = mfi_stocks.sort_values('mfi_div_strength', ascending=False)

        stocks_list = []
        for _, row in mfi_stocks.iterrows():
            stocks_list.append({
                'ticker': row['ticker'],
                'name': row['name'],
                'price': float(row['current_price']),
                'strength': int(row['mfi_div_strength']),
                'reason': row['mfi_div_reason'],
                'grade': row['investment_grade'],
                'rsi': float(row['rsi']),
                'mfi': float(row['mfi'])
            })

        return jsonify({'stocks': stocks_list})

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/dividend-stocks')
def get_dividend_stocks():
    """Get dividend investment opportunity stocks"""
    try:
        if not os.path.exists(DIVIDEND_FILE):
            return jsonify({'error': 'Dividend file not found. Please run dividend_analysis.py first.'})

        df = pd.read_csv(DIVIDEND_FILE, dtype={'ticker': str})
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        # Sort by dividend score
        df = df.sort_values('dividend_score', ascending=False)

        stocks_list = []
        for _, row in df.iterrows():
            stocks_list.append({
                'ticker': row['ticker'],
                'name': row['name'],
                'price': float(row['current_price']),
                'annual_dividend': float(row['annual_dividend']),
                'dividend_yield': float(row['dividend_yield']),
                'dividend_growth_rate': float(row['dividend_growth_rate']),
                'dividend_score': float(row['dividend_score']),
                'dividend_grade': row['dividend_grade'],
                'long_term_strength': int(row['long_term_strength']),
                'long_term_reason': row['long_term_reason'],
                'payout_ratio': float(row['payout_ratio']),
                'years_with_dividends': int(row['years_with_dividends']),
                'five_year_avg_yield': float(row['five_year_avg_yield']),
                'three_year_avg_dividend': float(row['three_year_avg_dividend'])
            })

        return jsonify({'stocks': stocks_list})

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/run-analysis', methods=['POST'])
def run_analysis():
    def run_scripts():
        try:
            # Use sys.executable to get current Python interpreter (Windows compatible)
            python_exe = sys.executable
            subprocess.run([python_exe, 'analysis2.py'], check=True)
            subprocess.run([python_exe, 'track_performance.py'], check=True)
            print("Analysis completed successfully!")
        except Exception as e:
            print(f"Error running analysis: {e}")
            traceback.print_exc()

    threading.Thread(target=run_scripts).start()
    return jsonify({'status': 'started'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
