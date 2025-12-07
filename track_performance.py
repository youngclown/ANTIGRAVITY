#!/usr/bin/env python3
"""
Performance Tracking Script
Tracks the performance of recommended stocks over time
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Configuration
HISTORY_FILE = 'recommendation_history.csv'
PRICES_FILE = 'daily_prices.csv'
PERFORMANCE_REPORT = 'performance_report.csv'


def load_data():
    """Load recommendation history and current prices"""
    print("Loading data...")

    if not os.path.exists(HISTORY_FILE):
        print(f"  Error: {HISTORY_FILE} not found. Run analysis first.")
        return None, None

    if not os.path.exists(PRICES_FILE):
        print(f"  Error: {PRICES_FILE} not found.")
        return None, None

    history_df = pd.read_csv(HISTORY_FILE, dtype={'ticker': str})
    history_df['ticker'] = history_df['ticker'].apply(lambda x: str(x).zfill(6))
    history_df['analysis_date'] = pd.to_datetime(history_df['analysis_date'])

    prices_df = pd.read_csv(PRICES_FILE, dtype={'ticker': str})
    prices_df['ticker'] = prices_df['ticker'].apply(lambda x: str(x).zfill(6))
    prices_df['date'] = pd.to_datetime(prices_df['date'])

    print(f"  Loaded {len(history_df)} historical recommendations")
    print(f"  Loaded {len(prices_df)} price records")

    return history_df, prices_df


def calculate_performance(history_df, prices_df):
    """Calculate performance for each recommendation"""
    print("\nCalculating performance...")

    results = []
    skipped = 0

    for _, rec in history_df.iterrows():
        ticker = rec['ticker']
        rec_date = rec['analysis_date']
        rec_price = rec['current_price']
        rec_grade = rec['investment_grade']

        # Get price data for this ticker
        ticker_prices = prices_df[prices_df['ticker'] == ticker].sort_values('date')

        if ticker_prices.empty:
            print(f"  No price data for ticker {ticker}")
            skipped += 1
            continue

        # Find prices after recommendation date (or closest date)
        future_prices = ticker_prices[ticker_prices['date'] >= rec_date]

        if len(future_prices) == 0:
            # If no exact match, use the closest available date
            closest_prices = ticker_prices[ticker_prices['date'] <= rec_date]
            if len(closest_prices) > 0:
                print(f"  Using closest price for {ticker} (rec date: {rec_date.strftime('%Y-%m-%d')})")
                future_prices = ticker_prices.tail(1)  # Use latest available
            else:
                print(f"  No suitable price data for {ticker}")
                skipped += 1
                continue

        # Current price
        current_price = future_prices.iloc[-1]['close']
        current_date = future_prices.iloc[-1]['date']

        # Calculate returns
        total_return_pct = ((current_price - rec_price) / rec_price) * 100

        # Calculate max gain and max drawdown
        future_closes = future_prices['close'].values
        max_price = future_closes.max()
        min_price = future_closes.min()

        max_gain_pct = ((max_price - rec_price) / rec_price) * 100
        max_drawdown_pct = ((min_price - rec_price) / rec_price) * 100

        # Holding period
        holding_days = (current_date - rec_date).days

        results.append({
            'ticker': ticker,
            'name': rec['name'],
            'recommendation_date': rec_date.strftime('%Y-%m-%d'),
            'recommendation_price': rec_price,
            'recommendation_grade': rec_grade,
            'current_date': current_date.strftime('%Y-%m-%d'),
            'current_price': round(current_price, 2),
            'total_return_pct': round(total_return_pct, 2),
            'max_gain_pct': round(max_gain_pct, 2),
            'max_drawdown_pct': round(max_drawdown_pct, 2),
            'holding_days': holding_days,
            'status': 'Profit' if total_return_pct > 0 else 'Loss'
        })

    print(f"\n  Processed {len(results)} recommendations successfully")
    if skipped > 0:
        print(f"  Skipped {skipped} recommendations due to missing data")

    return pd.DataFrame(results)


def generate_performance_report(perf_df):
    """Generate performance summary report"""
    if perf_df.empty:
        print("\n" + "=" * 80)
        print("No performance data available.")
        print("=" * 80)
        print("\nNote: Performance tracking requires historical recommendations.")
        print("Recommendations are tracked over time as the market moves.")
        print("Run analysis again tomorrow to see performance data!")
        return

    print("\n" + "=" * 80)
    print("Performance Report")
    print("=" * 80)

    # Overall statistics
    total_recs = len(perf_df)
    profitable = len(perf_df[perf_df['total_return_pct'] > 0])
    win_rate = (profitable / total_recs * 100) if total_recs > 0 else 0

    avg_return = perf_df['total_return_pct'].mean()
    median_return = perf_df['total_return_pct'].median()

    print(f"\nOverall Performance:")
    print(f"  Total Recommendations: {total_recs}")
    print(f"  Profitable Trades: {profitable} ({win_rate:.1f}%)")
    print(f"  Average Return: {avg_return:.2f}%")
    print(f"  Median Return: {median_return:.2f}%")

    # Performance by grade
    print(f"\nPerformance by Grade:")
    for grade in ['S', 'A', 'B', 'C']:
        grade_df = perf_df[perf_df['recommendation_grade'] == grade]
        if not grade_df.empty:
            grade_avg = grade_df['total_return_pct'].mean()
            grade_count = len(grade_df)
            grade_win = len(grade_df[grade_df['total_return_pct'] > 0])
            print(f"  Grade {grade}: {grade_count} stocks, Avg Return: {grade_avg:.2f}%, Win Rate: {grade_win}/{grade_count}")

    # Top performers
    print(f"\nTop 10 Performers:")
    print("-" * 80)
    top10 = perf_df.nlargest(10, 'total_return_pct')[['ticker', 'name', 'recommendation_grade', 'total_return_pct', 'holding_days']]
    for _, row in top10.iterrows():
        print(f"  {row['ticker']} | {row['name'][:20]:20s} | {row['recommendation_grade']} | Return: {row['total_return_pct']:6.2f}% | Days: {row['holding_days']}")

    # Worst performers
    print(f"\nWorst 10 Performers:")
    print("-" * 80)
    worst10 = perf_df.nsmallest(10, 'total_return_pct')[['ticker', 'name', 'recommendation_grade', 'total_return_pct', 'holding_days']]
    for _, row in worst10.iterrows():
        print(f"  {row['ticker']} | {row['name'][:20]:20s} | {row['recommendation_grade']} | Return: {row['total_return_pct']:6.2f}% | Days: {row['holding_days']}")

    print("\n" + "=" * 80)


def main():
    """Main execution"""
    print("=" * 80)
    print("Stock Recommendation Performance Tracker")
    print("=" * 80)

    # Load data
    history_df, prices_df = load_data()

    if history_df is None or prices_df is None:
        print("\nFailed to load data. Exiting.")
        return

    # Calculate performance
    perf_df = calculate_performance(history_df, prices_df)

    if perf_df.empty:
        print("\nNo performance data to report.")
        return

    # Save performance report
    perf_df.to_csv(PERFORMANCE_REPORT, index=False)
    print(f"\n✓ Saved performance report to {PERFORMANCE_REPORT}")

    # Generate summary
    generate_performance_report(perf_df)


if __name__ == '__main__':
    main()
