#!/usr/bin/env python3
"""
Stock Analysis Engine - Wave Theory & Technical Analysis
Analyzes Korean stocks using Wave Theory, technical indicators, and market regimes
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Configuration
PRICES_FILE = 'daily_prices.csv'
OUTPUT_FILE = 'wave_transition_analysis_results.csv'
HISTORY_FILE = 'recommendation_history.csv'

# Wave Theory Parameters
WAVE_PERIODS = {
    'short': 20,   # Short-term wave (4 weeks)
    'medium': 60,  # Medium-term wave (3 months)
    'long': 120    # Long-term wave (6 months)
}


def load_price_data():
    """Load and prepare price data"""
    print("Loading price data...")

    try:
        df = pd.read_csv(PRICES_FILE, dtype={'ticker': str})
        df['date'] = pd.to_datetime(df['date'])
        df['ticker'] = df['ticker'].apply(lambda x: str(x).zfill(6))

        print(f"  Loaded {len(df)} records for {df['ticker'].nunique()} tickers")
        print(f"  Date range: {df['date'].min()} to {df['date'].max()}")

        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None


def calculate_technical_indicators(df_ticker):
    """
    Calculate technical indicators for a single ticker
    - Moving Averages (MA5, MA20, MA60, MA120)
    - RSI (14-day)
    - MACD
    - Bollinger Bands
    """
    df = df_ticker.copy().sort_values('date')

    # Moving Averages
    df['ma5'] = df['close'].rolling(window=5).mean()
    df['ma20'] = df['close'].rolling(window=20).mean()
    df['ma60'] = df['close'].rolling(window=60).mean()
    df['ma120'] = df['close'].rolling(window=120).mean()

    # RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = df['close'].ewm(span=12, adjust=False).mean()
    ema26 = df['close'].ewm(span=26, adjust=False).mean()
    df['macd'] = ema12 - ema26
    df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
    df['macd_histogram'] = df['macd'] - df['macd_signal']

    # Bollinger Bands
    df['bb_middle'] = df['close'].rolling(window=20).mean()
    bb_std = df['close'].rolling(window=20).std()
    df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
    df['bb_lower'] = df['bb_middle'] - (bb_std * 2)

    # Volume indicators
    df['volume_ma20'] = df['volume'].rolling(window=20).mean()
    df['volume_ratio'] = df['volume'] / df['volume_ma20']

    return df


def detect_wave_stage(df_ticker):
    """
    Detect wave stage based on Wave Theory

    Wave Stages:
    1. Accumulation (바닥권 매집) - Wave 1
    2. Markup (상승파동) - Wave 3
    3. Distribution (고점권 분산) - Wave 5
    4. Markdown (하락파동) - Wave 2/4
    """
    df = df_ticker.copy().sort_values('date')

    if len(df) < WAVE_PERIODS['long']:
        return 'Unknown', 0

    latest = df.iloc[-1]

    # Price position relative to moving averages
    price = latest['close']
    ma20 = latest['ma20']
    ma60 = latest['ma60']
    ma120 = latest['ma120']

    # Price momentum
    price_change_20d = (price - df.iloc[-20]['close']) / df.iloc[-20]['close']
    price_change_60d = (price - df.iloc[-60]['close']) / df.iloc[-60]['close'] if len(df) >= 60 else 0

    # Moving average alignment
    ma_aligned_bullish = ma20 > ma60 > ma120
    ma_aligned_bearish = ma20 < ma60 < ma120

    # RSI
    rsi = latest['rsi']

    # MACD
    macd_bullish = latest['macd'] > latest['macd_signal']

    # Volume trend
    volume_increasing = latest['volume_ratio'] > 1.2

    # Wave stage detection logic
    wave_score = 0

    # Accumulation Wave (Wave 1) - Bottoming pattern
    if (price < ma60 and price > ma120 * 0.95 and
        rsi < 40 and rsi > 25 and
        macd_bullish and volume_increasing):
        wave_stage = 'Wave 1 (Accumulation)'
        wave_score = 8

    # Early Markup (Wave 3 Beginning)
    elif (price > ma20 and ma_aligned_bullish and
          rsi > 50 and rsi < 70 and
          macd_bullish and price_change_20d > 0.05):
        wave_stage = 'Wave 3 (Early Markup)'
        wave_score = 9

    # Strong Markup (Wave 3 Peak)
    elif (price > ma20 * 1.1 and ma_aligned_bullish and
          rsi > 70 and macd_bullish and
          price_change_20d > 0.15):
        wave_stage = 'Wave 3 (Strong Markup)'
        wave_score = 7  # Lower score due to overbought

    # Distribution (Wave 5) - Topping pattern
    elif (price > ma20 * 1.15 and rsi > 75 and
          not macd_bullish and volume_increasing):
        wave_stage = 'Wave 5 (Distribution)'
        wave_score = 3  # Avoid - likely to reverse

    # Correction (Wave 2/4)
    elif (ma_aligned_bearish and rsi < 50 and
          not macd_bullish and price_change_20d < -0.05):
        wave_stage = 'Wave 2/4 (Correction)'
        wave_score = 4

    # Consolidation
    elif (abs(price_change_20d) < 0.05 and
          35 < rsi < 65):
        wave_stage = 'Consolidation'
        wave_score = 5

    else:
        wave_stage = 'Neutral'
        wave_score = 5

    return wave_stage, wave_score


def analyze_supply_demand(df_ticker):
    """
    Analyze supply/demand dynamics

    Returns:
    - stage: 'Strong Demand', 'Balanced', 'Strong Supply'
    - score: 0-10
    """
    df = df_ticker.copy().sort_values('date')

    if len(df) < 20:
        return 'Unknown', 5

    latest = df.iloc[-1]
    recent_20d = df.tail(20)

    # Volume analysis
    avg_volume = recent_20d['volume'].mean()
    recent_volume = latest['volume']
    volume_trend = recent_volume / avg_volume

    # Price-volume correlation
    price_up_days = recent_20d[recent_20d['close'] > recent_20d['close'].shift(1)]
    price_down_days = recent_20d[recent_20d['close'] < recent_20d['close'].shift(1)]

    avg_volume_up = price_up_days['volume'].mean() if len(price_up_days) > 0 else 0
    avg_volume_down = price_down_days['volume'].mean() if len(price_down_days) > 0 else 0

    # Demand is strong if volume is higher on up days
    if avg_volume_up > avg_volume_down * 1.3 and volume_trend > 1.2:
        stage = 'Strong Demand'
        score = 8
    elif avg_volume_down > avg_volume_up * 1.3 and volume_trend > 1.2:
        stage = 'Strong Supply'
        score = 3
    elif 0.8 < volume_trend < 1.2:
        stage = 'Balanced'
        score = 5
    else:
        stage = 'Weak Activity'
        score = 4

    return stage, score


def detect_rsi_pullback_opportunity(df_ticker):
    """
    RSI 눌림목 전략 (RSI Pullback Strategy) - 개선 버전

    핵심 원리: 상승 추세 종목의 일시적 조정을 매수 기회로 활용

    ⚠️ 중요: 하락 추세 전환을 방지하기 위한 다중 필터링

    매수 조건:
    1. 추세 확인:
       - 20일선 & 60일선 모두 상승 중
       - 이동평균선 정배열 (MA20 > MA60)
    2. 과매도: RSI(14) <= 50
    3. 지지선: 20일선 또는 60일선 근처
    4. 하락 추세 전환 방지:
       - MACD가 여전히 양수
       - 최근 10일 하락폭이 과도하지 않음 (<-15%)

    Returns:
    - is_opportunity: True/False
    - strength: 매수 강도 (0-10)
    - reason: 판단 근거
    """
    df = df_ticker.copy().sort_values('date')

    if len(df) < 80:
        return False, 0, 'Insufficient data'

    latest = df.iloc[-1]
    day_10_ago = df.iloc[-10] if len(df) >= 10 else df.iloc[0]
    day_20_ago = df.iloc[-20] if len(df) >= 20 else df.iloc[0]

    # ========== 1. 추세 확인 (가장 중요!) ==========
    current_ma20 = latest['ma20']
    current_ma60 = latest['ma60']
    current_ma120 = latest['ma120']

    ma20_10d_ago = day_10_ago['ma20']
    ma60_20d_ago = day_20_ago['ma60']

    if pd.isna(current_ma20) or pd.isna(current_ma60):
        return False, 0, 'MA not available'

    # A. 20일선 상승 확인 (최근 추세)
    ma20_rising = current_ma20 > ma20_10d_ago
    ma20_rise_pct = ((current_ma20 - ma20_10d_ago) / ma20_10d_ago) * 100 if ma20_10d_ago > 0 else 0

    # B. 60일선 상승 확인 (중기 추세)
    ma60_rising = current_ma60 > ma60_20d_ago
    ma60_rise_pct = ((current_ma60 - ma60_20d_ago) / ma60_20d_ago) * 100 if ma60_20d_ago > 0 else 0

    # C. 이동평균선 정배열 확인 (추세 강도)
    ma_aligned = current_ma20 > current_ma60
    if not pd.isna(current_ma120):
        ma_aligned = ma_aligned and (current_ma60 > current_ma120)

    # ⚠️ 하락 추세 전환 방지: 20일선, 60일선 둘 다 상승 중이어야 함
    strong_trend = ma20_rising and ma60_rising and ma_aligned

    if not strong_trend:
        return False, 0, '하락추세전환위험'

    # ========== 2. 과매도 확인 ==========
    rsi = latest['rsi']
    if pd.isna(rsi):
        return False, 0, 'RSI not available'

    rsi_oversold = rsi <= 50

    # ========== 3. 지지선 확인 (20일선 또는 60일선) ==========
    current_price = latest['close']

    # A. 20일선 지지 (사용자 요청)
    distance_from_ma20 = ((current_price - current_ma20) / current_ma20) * 100
    near_ma20 = -8 <= distance_from_ma20 <= 5  # 20일선 근처

    # B. 60일선 지지
    distance_from_ma60 = ((current_price - current_ma60) / current_ma60) * 100
    near_ma60 = -12 <= distance_from_ma60 <= 8  # 60일선 근처

    # 둘 중 하나라도 지지선 근처
    near_support = near_ma20 or near_ma60
    support_line = "20일선" if near_ma20 else "60일선"

    # ========== 4. 하락 추세 전환 방지 체크 ==========
    # A. 최근 하락폭 확인
    price_change_10d = ((current_price - df.iloc[-10]['close']) / df.iloc[-10]['close']) * 100 if len(df) >= 10 else 0
    price_change_5d = ((current_price - df.iloc[-5]['close']) / df.iloc[-5]['close']) * 100 if len(df) >= 5 else 0

    # 10일 하락폭이 -15% 이상이면 추세 전환 의심
    excessive_drop = price_change_10d < -15

    # B. MACD 확인 (여전히 상승 모멘텀이 있는지)
    macd_positive = latest['macd'] > 0 if 'macd' in latest else True

    if excessive_drop:
        return False, 0, '과도한하락-추세전환의심'

    # ========== 5. 거래량 확인 ==========
    volume_ratio = latest['volume_ratio'] if 'volume_ratio' in latest else 1.0
    good_volume = volume_ratio > 0.8

    # ========== 최종 기회 판단 ==========
    is_opportunity = strong_trend and rsi_oversold and near_support and not excessive_drop

    # ========== 강도 계산 (0-10) ==========
    strength = 0
    reasons = []

    # 추세 강도 (최대 4점)
    if ma20_rising and ma60_rising:
        strength += 3
        reasons.append(f'강한상승추세(MA20+{ma20_rise_pct:.1f}%,MA60+{ma60_rise_pct:.1f}%)')
    elif ma60_rising:
        strength += 2
        reasons.append(f'상승추세(MA60+{ma60_rise_pct:.1f}%)')

    if ma_aligned:
        strength += 1
        reasons.append('정배열')

    # RSI 과매도 (최대 3점)
    if rsi <= 30:
        strength += 3
        reasons.append(f'강한과매도(RSI{rsi:.0f})')
    elif rsi <= 40:
        strength += 2
        reasons.append(f'과매도(RSI{rsi:.0f})')
    elif rsi <= 50:
        strength += 1
        reasons.append(f'눌림목(RSI{rsi:.0f})')

    # 지지선 근접 (최대 2점)
    if near_ma20:
        strength += 2
        reasons.append(f'{support_line}지지({distance_from_ma20:+.1f}%)')
    elif near_ma60:
        strength += 1
        reasons.append(f'{support_line}지지({distance_from_ma60:+.1f}%)')

    # MACD 양호 (1점)
    if macd_positive:
        strength += 1
        reasons.append('MACD양호')

    # 거래량 (1점)
    if good_volume:
        strength += 1
        reasons.append('거래량양호')

    reason = ', '.join(reasons) if reasons else 'No opportunity'

    return is_opportunity, strength, reason


def detect_volatility_breakout(df_ticker):
    """
    래리 윌리엄스 변동성 돌파 전략 (Larry Williams Volatility Breakout)

    핵심 원리: 전일 변동폭을 활용한 당일 돌파 매수 전략

    매수 조건:
    - 당일 가격 > 당일 시가 + (전일 변동폭 * k)
    - k = 0.5 (일반적으로 사용되는 값)

    장점:
    - 추세가 터질 때만 진입 (강한 모멘텀 확인)
    - 하락장에서 방어력이 좋음
    - 시스템 트레이딩에 최적화

    단점:
    - 횡보장에서 휩소(whipsaw) 가능성

    ⚠️ 횡보장 필터링:
    - 20일간 변동성이 너무 낮으면 제외
    - 최근 추세가 명확한 경우만 선택

    Returns:
    - is_breakout: 돌파 여부
    - strength: 돌파 강도 (0-10)
    - reason: 판단 근거
    - target_price: 매수 목표가
    """
    df = df_ticker.copy().sort_values('date')

    if len(df) < 30:
        return False, 0, 'Insufficient data', 0

    latest = df.iloc[-1]
    prev_day = df.iloc[-2]

    # ========== 1. 전일 변동폭 계산 ==========
    prev_high = prev_day['high']
    prev_low = prev_day['low']
    prev_range = prev_high - prev_low

    if prev_range <= 0:
        return False, 0, 'Invalid prev range', 0

    # ========== 2. 돌파 목표가 계산 (k=0.5) ==========
    k = 0.5
    today_open = latest['open']
    breakout_target = today_open + (prev_range * k)

    # ========== 3. 현재가가 목표가를 돌파했는지 확인 ==========
    current_price = latest['close']
    is_breakout_today = current_price > breakout_target

    # ========== 4. 횡보장 필터링 (중요!) ==========
    recent_20d = df.tail(20)

    # A. 20일 평균 변동폭 계산
    avg_range_20d = (recent_20d['high'] - recent_20d['low']).mean()
    avg_price_20d = recent_20d['close'].mean()
    avg_volatility_pct = (avg_range_20d / avg_price_20d) * 100

    # B. 변동성이 너무 낮으면 횡보장으로 판단 (1.5% 미만)
    if avg_volatility_pct < 1.5:
        return False, 0, '횡보장-변동성부족', breakout_target

    # C. 20일 가격 추세 확인
    price_20d_ago = df.iloc[-20]['close']
    price_trend_20d = ((current_price - price_20d_ago) / price_20d_ago) * 100

    # 너무 약한 추세도 횡보장 (±3% 이내)
    if -3 < price_trend_20d < 3:
        return False, 0, '횡보장-추세부족', breakout_target

    # ========== 5. 추가 필터: 거래량 확인 ==========
    volume_ratio = latest['volume_ratio'] if 'volume_ratio' in latest else 1.0
    strong_volume = volume_ratio > 1.0  # 평균 이상 거래량

    # ========== 6. 추가 필터: 상승 돌파만 고려 ==========
    # 하락 돌파는 전략에 적합하지 않음
    is_upward_breakout = current_price > today_open

    if not is_upward_breakout:
        return False, 0, '하락돌파제외', breakout_target

    # ========== 7. 강도 계산 (0-10) ==========
    strength = 0
    reasons = []

    # 돌파 여부 (기본 4점)
    if is_breakout_today:
        strength += 4
        breakout_pct = ((current_price - breakout_target) / breakout_target) * 100
        reasons.append(f'돌파성공({breakout_pct:+.1f}%)')
    else:
        # 목표가 근접 (90% 이상)
        proximity = (current_price / breakout_target) * 100
        if proximity >= 98:
            strength += 3
            reasons.append(f'목표가근접({proximity:.1f}%)')
        elif proximity >= 95:
            strength += 2
            reasons.append(f'목표가근접({proximity:.1f}%)')
        elif proximity >= 90:
            strength += 1
            reasons.append(f'목표가근접({proximity:.1f}%)')
        else:
            return False, 0, '목표가미달', breakout_target

    # 변동성 충분 (2점)
    if avg_volatility_pct >= 3.0:
        strength += 2
        reasons.append(f'높은변동성({avg_volatility_pct:.1f}%)')
    elif avg_volatility_pct >= 2.0:
        strength += 1
        reasons.append(f'적정변동성({avg_volatility_pct:.1f}%)')

    # 추세 강도 (2점)
    if abs(price_trend_20d) >= 10:
        strength += 2
        reasons.append(f'강한추세({price_trend_20d:+.1f}%)')
    elif abs(price_trend_20d) >= 5:
        strength += 1
        reasons.append(f'추세존재({price_trend_20d:+.1f}%)')

    # 거래량 (1점)
    if strong_volume:
        strength += 1
        reasons.append(f'거래량증가({volume_ratio:.1f}x)')

    # RSI 확인 (과열 체크, 1점)
    rsi = latest['rsi'] if 'rsi' in latest and not pd.isna(latest['rsi']) else 50
    if rsi < 80:  # 과열 아님
        strength += 1
        reasons.append(f'RSI정상({rsi:.0f})')

    reason = ', '.join(reasons) if reasons else 'No breakout'

    # 최소 강도 3 이상만 기회로 판단
    is_opportunity = strength >= 3

    return is_opportunity, strength, reason, round(breakout_target, 2)


def calculate_investment_score(wave_score, sd_score, rsi, macd_bullish, price_trend):
    """
    Calculate final investment score (0-100)

    Weights:
    - Wave Stage: 40%
    - Supply/Demand: 30%
    - Technical Indicators: 30%
    """
    # Normalize wave score (0-10) to 0-40
    wave_component = (wave_score / 10) * 40

    # Normalize S/D score (0-10) to 0-30
    sd_component = (sd_score / 10) * 30

    # Technical score (0-30)
    tech_score = 0

    # RSI contribution (0-10)
    if 40 < rsi < 70:  # Ideal range
        tech_score += 10
    elif 30 < rsi < 80:
        tech_score += 7
    else:
        tech_score += 3

    # MACD contribution (0-10)
    if macd_bullish:
        tech_score += 10
    else:
        tech_score += 3

    # Price trend contribution (0-10)
    if price_trend > 0.1:  # Strong uptrend
        tech_score += 10
    elif price_trend > 0:
        tech_score += 7
    else:
        tech_score += 3

    total_score = wave_component + sd_component + tech_score

    return round(total_score, 2)


def assign_investment_grade(score):
    """
    Assign investment grade based on score

    Grades:
    - S: 80-100 (Strong Buy)
    - A: 70-79 (Buy)
    - B: 60-69 (Hold)
    - C: 50-59 (Caution)
    - D: 0-49 (Avoid)
    """
    if score >= 80:
        return 'S'
    elif score >= 70:
        return 'A'
    elif score >= 60:
        return 'B'
    elif score >= 50:
        return 'C'
    else:
        return 'D'


def analyze_stock(ticker, df_all):
    """Analyze a single stock"""
    df_ticker = df_all[df_all['ticker'] == ticker].copy()

    if len(df_ticker) < WAVE_PERIODS['long']:
        return None

    # Calculate technical indicators
    df_ticker = calculate_technical_indicators(df_ticker)

    # Get latest data
    latest = df_ticker.sort_values('date').iloc[-1]

    # Detect wave stage
    wave_stage, wave_score = detect_wave_stage(df_ticker)

    # Analyze supply/demand
    sd_stage, sd_score = analyze_supply_demand(df_ticker)

    # RSI 눌림목 전략 체크
    rsi_pullback_opportunity, rsi_pullback_strength, rsi_pullback_reason = detect_rsi_pullback_opportunity(df_ticker)

    # 변동성 돌파 전략 체크
    volatility_breakout, vb_strength, vb_reason, vb_target = detect_volatility_breakout(df_ticker)

    # Calculate price trends
    df_sorted = df_ticker.sort_values('date')
    if len(df_sorted) >= 20:
        price_change_20d = (latest['close'] - df_sorted.iloc[-20]['close']) / df_sorted.iloc[-20]['close']
    else:
        price_change_20d = 0

    # MACD signal
    macd_bullish = latest['macd'] > latest['macd_signal']

    # Calculate investment score
    inv_score = calculate_investment_score(
        wave_score,
        sd_score,
        latest['rsi'],
        macd_bullish,
        price_change_20d
    )

    # Assign grade
    inv_grade = assign_investment_grade(inv_score)

    return {
        'ticker': ticker,
        'name': latest['name'],
        'current_price': round(latest['close'], 2),
        'wave_stage': wave_stage,
        'wave_score': wave_score,
        'supply_demand_stage': sd_stage,
        'supply_demand_score': sd_score,
        'rsi': round(latest['rsi'], 2),
        'macd_bullish': macd_bullish,
        'price_change_20d': round(price_change_20d, 4),
        'volume_ratio': round(latest['volume_ratio'], 2),
        'ma20': round(latest['ma20'], 2),
        'ma60': round(latest['ma60'], 2),
        'final_investment_score': inv_score,
        'investment_grade': inv_grade,
        'rsi_pullback_opportunity': rsi_pullback_opportunity,
        'rsi_pullback_strength': rsi_pullback_strength,
        'rsi_pullback_reason': rsi_pullback_reason,
        'volatility_breakout': volatility_breakout,
        'vb_strength': vb_strength,
        'vb_reason': vb_reason,
        'vb_target': vb_target,
        'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }


def save_recommendations(results_df):
    """Save top recommendations to history file"""
    if results_df.empty:
        return

    # Filter S and A grades
    top_picks = results_df[results_df['investment_grade'].isin(['S', 'A'])].copy()

    if top_picks.empty:
        print("No S or A grade stocks found.")
        return

    # Add to history
    import os
    if os.path.exists(HISTORY_FILE):
        history_df = pd.read_csv(HISTORY_FILE, dtype={'ticker': str})
        history_df = pd.concat([history_df, top_picks], ignore_index=True)
    else:
        history_df = top_picks

    history_df.to_csv(HISTORY_FILE, index=False)
    print(f"  Saved {len(top_picks)} recommendations to {HISTORY_FILE}")


def main():
    """Main analysis execution"""
    print("=" * 60)
    print("Stock Analysis Engine - Wave Theory")
    print("=" * 60)

    # Load data
    df = load_price_data()
    if df is None:
        print("Failed to load data. Please run create_complete_daily_prices.py first.")
        return

    # Get unique tickers
    tickers = df['ticker'].unique()
    print(f"\nAnalyzing {len(tickers)} stocks...")

    # Analyze each stock
    results = []
    for i, ticker in enumerate(tickers, 1):
        if i % 10 == 0:
            print(f"  Progress: {i}/{len(tickers)}")

        result = analyze_stock(ticker, df)
        if result:
            results.append(result)

    # Create results dataframe
    results_df = pd.DataFrame(results)

    if results_df.empty:
        print("\nNo analysis results generated.")
        return

    # Sort by score
    results_df = results_df.sort_values('final_investment_score', ascending=False)

    # Save results
    results_df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"\n[OK] Analysis complete! Saved {len(results_df)} results to {OUTPUT_FILE}")

    # Save recommendations
    save_recommendations(results_df)

    # Display summary
    print("\n" + "=" * 60)
    print("Analysis Summary")
    print("=" * 60)
    print(f"Total stocks analyzed: {len(results_df)}")
    print(f"\nGrade Distribution:")
    print(results_df['investment_grade'].value_counts().sort_index())

    print(f"\nTop 10 Recommendations:")
    print("-" * 60)
    top10 = results_df.head(10)[['ticker', 'name', 'investment_grade', 'final_investment_score', 'wave_stage']]
    for _, row in top10.iterrows():
        print(f"  {row['ticker']} | {row['name'][:15]:15s} | {row['investment_grade']} ({row['final_investment_score']:5.1f}) | {row['wave_stage']}")

    # RSI 눌림목 기회 종목
    print(f"\n[RSI Pullback Opportunities]")
    print("-" * 80)
    rsi_pullback_stocks = results_df[results_df['rsi_pullback_opportunity'] == True].copy()

    if not rsi_pullback_stocks.empty:
        # 강도 순으로 정렬
        rsi_pullback_stocks = rsi_pullback_stocks.sort_values('rsi_pullback_strength', ascending=False)
        print(f"Found {len(rsi_pullback_stocks)} stocks with RSI pullback opportunities:\n")

        for _, row in rsi_pullback_stocks.iterrows():
            strength_bar = '#' * int(row['rsi_pullback_strength'])
            print(f"  {row['ticker']} | {row['name'][:12]:12s} | "
                  f"Strength {row['rsi_pullback_strength']:2.0f}/10 {strength_bar:10s} | "
                  f"Price {row['current_price']:,.0f}won")
            print(f"         -> {row['rsi_pullback_reason']}")
            print()

        # RSI 눌림목 종목을 별도 파일로 저장
        rsi_file = 'rsi_pullback_opportunities.csv'
        rsi_pullback_stocks.to_csv(rsi_file, index=False, encoding='utf-8-sig')
        print(f"[OK] RSI pullback stocks saved: {len(rsi_pullback_stocks)} stocks -> {rsi_file}")
    else:
        print("  No RSI pullback opportunities found.")
        print("  (Conditions: Uptrend + RSI<=50 + Near MA20/MA60)")

    # 변동성 돌파 기회 종목
    print(f"\n[Volatility Breakout Opportunities]")
    print("-" * 80)
    vb_stocks = results_df[results_df['volatility_breakout'] == True].copy()

    if not vb_stocks.empty:
        # 강도 순으로 정렬
        vb_stocks = vb_stocks.sort_values('vb_strength', ascending=False)
        print(f"Found {len(vb_stocks)} stocks with volatility breakout opportunities:\n")

        for _, row in vb_stocks.iterrows():
            strength_bar = '#' * int(row['vb_strength'])
            print(f"  {row['ticker']} | {row['name'][:12]:12s} | "
                  f"Strength {row['vb_strength']:2.0f}/10 {strength_bar:10s} | "
                  f"Price {row['current_price']:,.0f}won | Target {row['vb_target']:,.0f}won")
            print(f"         -> {row['vb_reason']}")
            print()

        # 변동성 돌파 종목을 별도 파일로 저장
        vb_file = 'volatility_breakout_opportunities.csv'
        vb_stocks.to_csv(vb_file, index=False, encoding='utf-8-sig')
        print(f"[OK] Volatility breakout stocks saved: {len(vb_stocks)} stocks -> {vb_file}")
    else:
        print("  No volatility breakout opportunities found.")
        print("  (Conditions: Price > Open + (PrevRange*0.5) + Clear trend)")

    print("\n" + "=" * 60)
    print("Next step: Start the dashboard with 'python flask_app.py'")
    print("=" * 60)


if __name__ == '__main__':
    main()
