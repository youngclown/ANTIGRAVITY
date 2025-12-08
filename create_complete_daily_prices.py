#!/usr/bin/env python3
"""
Data Collection Script for Korean Stocks
Fetches historical price data from Yahoo Finance for KOSPI/KOSDAQ stocks
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import time
from tqdm import tqdm
import requests
from bs4 import BeautifulSoup
import os

# Configuration
OUTPUT_FILE = 'daily_prices.csv'
TICKER_MAP_FILE = 'ticker_to_yahoo_map.csv'
LOOKBACK_DAYS = 730  # 2 years of data


def get_kospi_kosdaq_tickers():
    """
    Fetch list of KOSPI and KOSDAQ stock tickers
    Returns a dictionary mapping ticker codes to company names
    """
    print("Fetching Korean stock tickers...")

    tickers = {}

    # Sample Korean stocks (expand this list or fetch from an API)
    # Format: 'ticker_code': 'company_name'
    sample_tickers = {
        '005930': '삼성전자',
        '000660': 'SK하이닉스',
        '035420': 'NAVER',
        '035720': '카카오',
        '051910': 'LG화학',
        '006400': '삼성SDI',
        '207940': '삼성바이오로직스',
        '005380': '현대차',
        '000270': '기아',
        '012330': '현대모비스',
        '028260': '삼성물산',
        '017670': 'SK텔레콤',
        '030200': 'KT',
        '032830': '삼성생명',
        '105560': 'KB금융',
        '055550': '신한지주',
        '086790': '하나금융지주',
        '015760': '한국전력',
        '003550': 'LG',
        '096770': 'SK이노베이션',
        '034730': 'SK',
        '018260': '삼성에스디에스',
        '068270': '셀트리온',
        '028300': 'HLB',
        '326030': 'SK바이오팜',
        '009150': '삼성전기',
        '000810': '삼성화재',
        '010130': '고려아연',
        '011170': '롯데케미칼',
        '009540': 'HD한국조선해양',
    }

    # Try to fetch more comprehensive list from Naver Finance
    try:
        # KOSPI
        url_kospi = 'https://finance.naver.com/sise/sise_market_sum.nhn?sosok=0&page=1'
        response = requests.get(url_kospi, headers={'User-Agent': 'Mozilla/5.0'})
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # Parse ticker list (simplified - may need adjustment)
            print("  Fetched KOSPI list")
    except Exception as e:
        print(f"  Warning: Could not fetch KOSPI list from Naver: {e}")

    # For now, use sample list
    tickers.update(sample_tickers)

    print(f"  Found {len(tickers)} tickers")
    return tickers


def create_ticker_mapping(tickers):
    """
    Create mapping between Korean ticker codes and Yahoo Finance tickers
    Korean stocks typically use .KS (KOSPI) or .KQ (KOSDAQ) suffix
    """
    print("Creating ticker mapping...")

    mapping = []
    for ticker_code, company_name in tickers.items():
        # Default to KOSPI (.KS), can be enhanced to detect KOSDAQ
        yahoo_ticker = f"{ticker_code}.KS"
        mapping.append({
            'ticker': ticker_code,
            'name': company_name,
            'yahoo_ticker': yahoo_ticker
        })

    df_map = pd.DataFrame(mapping)
    df_map.to_csv(TICKER_MAP_FILE, index=False)
    print(f"  Saved ticker mapping to {TICKER_MAP_FILE}")

    return df_map


def fetch_index_data(lookback_days=LOOKBACK_DAYS):
    """
    Fetch KOSPI and KOSDAQ index data for Dual Momentum strategy
    """
    print(f"\nFetching index data ({lookback_days} days)...")

    index_data = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=lookback_days)

    indices = {
        '^KS11': 'KOSPI',
        '^KQ11': 'KOSDAQ'
    }

    for index_ticker, index_name in indices.items():
        try:
            print(f"  Downloading {index_name}...")
            index = yf.Ticker(index_ticker)
            hist = index.history(start=start_date, end=end_date)

            if not hist.empty:
                hist = hist.reset_index()
                hist['ticker'] = index_ticker
                hist['name'] = index_name

                hist = hist.rename(columns={
                    'Date': 'date',
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low',
                    'Close': 'close',
                    'Volume': 'volume'
                })

                hist = hist[['date', 'ticker', 'name', 'open', 'high', 'low', 'close', 'volume']]
                index_data.append(hist)
                print(f"  [OK] {index_name}: {len(hist)} records")
            else:
                print(f"  [FAIL] Failed to fetch {index_name}")
        except Exception as e:
            print(f"  [ERROR] Error fetching {index_name}: {e}")

    return index_data


def fetch_historical_data(ticker_map, lookback_days=LOOKBACK_DAYS):
    """
    Fetch historical price data for all tickers
    """
    print(f"\nFetching historical data ({lookback_days} days)...")

    all_data = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=lookback_days)

    failed_tickers = []

    for idx, row in tqdm(ticker_map.iterrows(), total=len(ticker_map), desc="Downloading"):
        ticker_code = row['ticker']
        yahoo_ticker = row['yahoo_ticker']
        company_name = row['name']

        try:
            # Fetch data from Yahoo Finance
            stock = yf.Ticker(yahoo_ticker)
            hist = stock.history(start=start_date, end=end_date)

            if hist.empty:
                # Try alternative suffix (.KQ for KOSDAQ)
                yahoo_ticker_alt = f"{ticker_code}.KQ"
                stock = yf.Ticker(yahoo_ticker_alt)
                hist = stock.history(start=start_date, end=end_date)

                if not hist.empty:
                    # Update mapping
                    ticker_map.loc[idx, 'yahoo_ticker'] = yahoo_ticker_alt

            if not hist.empty:
                # Process data
                hist = hist.reset_index()
                hist['ticker'] = ticker_code
                hist['name'] = company_name

                # Rename columns
                hist = hist.rename(columns={
                    'Date': 'date',
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low',
                    'Close': 'close',
                    'Volume': 'volume'
                })

                # Select relevant columns
                hist = hist[['date', 'ticker', 'name', 'open', 'high', 'low', 'close', 'volume']]
                all_data.append(hist)
            else:
                failed_tickers.append(ticker_code)

            # Rate limiting
            time.sleep(0.1)

        except Exception as e:
            print(f"\n  Error fetching {ticker_code} ({company_name}): {e}")
            failed_tickers.append(ticker_code)
            continue

    if failed_tickers:
        print(f"\n  Warning: Failed to fetch {len(failed_tickers)} tickers: {failed_tickers}")

    # Fetch index data
    index_data = fetch_index_data(lookback_days)
    if index_data:
        all_data.extend(index_data)

    # Combine all data
    if all_data:
        df_combined = pd.concat(all_data, ignore_index=True)
        df_combined['date'] = pd.to_datetime(df_combined['date']).dt.strftime('%Y-%m-%d')

        # Save to CSV
        df_combined.to_csv(OUTPUT_FILE, index=False)
        print(f"\n[OK] Saved {len(df_combined)} records to {OUTPUT_FILE}")
        print(f"  Tickers: {df_combined['ticker'].nunique()}")
        print(f"  Date range: {df_combined['date'].min()} to {df_combined['date'].max()}")

        # Update ticker map
        ticker_map.to_csv(TICKER_MAP_FILE, index=False)

        return df_combined
    else:
        print("\n[FAIL] No data fetched!")
        return None


def update_existing_data():
    """
    Update existing daily_prices.csv with latest data
    """
    print("\nChecking for existing data...")

    if not os.path.exists(OUTPUT_FILE):
        print("  No existing file found. Will create new one.")
        return None

    try:
        df_existing = pd.read_csv(OUTPUT_FILE, dtype={'ticker': str})
        df_existing['date'] = pd.to_datetime(df_existing['date'])

        latest_date = df_existing['date'].max()
        print(f"  Existing data up to: {latest_date.strftime('%Y-%m-%d')}")

        days_behind = (datetime.now() - latest_date).days

        if days_behind <= 1:
            print("  Data is up to date!")
            return df_existing
        else:
            print(f"  Data is {days_behind} days behind. Updating...")
            return df_existing

    except Exception as e:
        print(f"  Error reading existing file: {e}")
        return None


def main():
    """
    Main execution function
    """
    print("=" * 60)
    print("Korean Stock Data Collection Script")
    print("=" * 60)

    # Check if we're updating existing data
    df_existing = update_existing_data()

    # Get ticker list
    tickers = get_kospi_kosdaq_tickers()

    # Create or load ticker mapping
    if os.path.exists(TICKER_MAP_FILE):
        ticker_map = pd.read_csv(TICKER_MAP_FILE, dtype={'ticker': str})
        print(f"Loaded existing ticker mapping: {len(ticker_map)} tickers")
    else:
        ticker_map = create_ticker_mapping(tickers)

    # Fetch historical data
    df_new = fetch_historical_data(ticker_map)

    if df_new is not None:
        print("\n" + "=" * 60)
        print("Data collection completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Run analysis: python analysis2.py")
        print("  2. Start dashboard: python flask_app.py")
    else:
        print("\n" + "=" * 60)
        print("Data collection failed!")
        print("=" * 60)


if __name__ == '__main__':
    main()
