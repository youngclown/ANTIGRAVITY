# 🚀 AI 주식 자동매매 분석 시스템 (ANTIGRAVITY)

한국 주식(KOSPI/KOSDAQ) 분석을 위한 Wave Theory 기반 AI 분석 시스템

## 📋 프로젝트 개요

**목표**: 한국 주식을 Wave Theory, 기술적 분석, 수급 분석을 통해 자동으로 분석하고 투자 추천을 제공하는 웹 대시보드

**주요 기능**:
- 📊 Wave Theory 기반 파동 분석 (1파~5파 감지)
- 📈 기술적 지표 분석 (MA, RSI, MACD, Bollinger Bands, MFI)
- 💹 수급 분석 (강세/약세 감지)
- 🎯 AI 기반 투자 등급 시스템 (S, A, B, C, D)
- 🔥 RSI 눌림목 매수 전략 (Pullback Trading)
- 🚀 변동성 돌파 전략 (Larry Williams Volatility Breakout)
- 💥 볼린저 밴드 스퀴즈 전략 (Bollinger Squeeze)
- 📊 MFI 다이버전스 전략 (MFI Divergence)
- 💰 배당주 장기투자 분석 (Dividend Analysis)
- 📱 실시간 대시보드 (다크 모드)
- 📉 성과 추적 시스템

**기술 스택**:
- Backend: Python, Flask, Pandas, yfinance
- Frontend: HTML5, Tailwind CSS, Lightweight Charts
- Data: Yahoo Finance, Naver Finance

## 📁 파일 구조

```
ai_jusic/
├── analysis2.py                    # 핵심 분석 엔진 (Wave Theory + 매매 전략)
├── dividend_analysis.py            # 배당주 분석 엔진
├── create_complete_daily_prices.py # 데이터 수집 스크립트
├── flask_app.py                    # Flask 웹 서버
├── track_performance.py            # 성과 추적 스크립트
├── requirements.txt                # Python 패키지 의존성
├── templates/
│   └── index.html                  # 대시보드 UI
├── daily_prices.csv                # (생성됨) 가격 데이터
├── ticker_to_yahoo_map.csv         # (생성됨) 티커 매핑
├── wave_transition_analysis_results.csv        # (생성됨) 분석 결과
├── recommendation_history.csv                  # (생성됨) 추천 이력
├── rsi_pullback_opportunities.csv              # (생성됨) RSI 눌림목 종목
├── volatility_breakout_opportunities.csv       # (생성됨) 변동성 돌파 종목
├── bollinger_squeeze_opportunities.csv         # (생성됨) 볼린저 스퀴즈 종목
├── mfi_divergence_opportunities.csv            # (생성됨) MFI 다이버전스 종목
└── dividend_opportunities.csv                  # (생성됨) 배당주 종목
```

## 🔧 설치 및 실행

### 1. 가상 환경 생성 (권장)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. 패키지 설치

```bash
pip install -r requirements.txt
```

### 3. 데이터 수집

처음 실행 시 과거 데이터를 수집합니다 (5-10분 소요):

```bash
python create_complete_daily_prices.py
```

이 스크립트는:
- 한국 주요 종목 리스트 생성
- Yahoo Finance에서 2년치 가격 데이터 다운로드
- `daily_prices.csv` 및 `ticker_to_yahoo_map.csv` 생성

### 4. 분석 실행

#### 기본 분석 (필수)
```bash
python analysis2.py
```

이 스크립트는:
- Wave Theory 분석 수행
- 기술적 지표 계산 (MA, RSI, MACD, Bollinger Bands, MFI 등)
- 수급 분석 수행
- 투자 점수 및 등급 부여
- **RSI 눌림목 매수 전략** 분석
- **변동성 돌파 전략** 분석
- **볼린저 밴드 스퀴즈 전략** 분석
- **MFI 다이버전스 전략** 분석
- `wave_transition_analysis_results.csv` 생성
- S, A 등급 종목을 `recommendation_history.csv`에 저장
- RSI 눌림목 종목을 `rsi_pullback_opportunities.csv`에 저장
- 변동성 돌파 종목을 `volatility_breakout_opportunities.csv`에 저장
- 볼린저 스퀴즈 종목을 `bollinger_squeeze_opportunities.csv`에 저장
- MFI 다이버전스 종목을 `mfi_divergence_opportunities.csv`에 저장

#### 배당 분석 (선택 사항)
```bash
python dividend_analysis.py
```

이 스크립트는:
- 배당수익률 분석
- 배당성장률 계산 (10년 CAGR)
- 배당 지속성 평가
- 배당성향 분석
- 장기투자 적합도 점수 계산
- `dividend_opportunities.csv` 생성
- 배당 등급 부여 (배당귀족 ~ 저배당주)

### 5. 대시보드 실행

```bash
python flask_app.py
```

브라우저에서 접속:
```
http://localhost:5001
```

### 6. 성과 추적 (선택 사항)

```bash
python track_performance.py
```

추천 종목의 성과를 분석하고 리포트 생성

## 📊 대시보드 기능

### 주요 화면
1. **Market Indices**: KOSPI, KOSDAQ, NASDAQ, S&P 500, USD/KRW, Dollar Index 등 주요 지수
2. **🎯 RSI 눌림목 매수 기회**: 상승 추세 눌림목 종목 표시 (접기/펼치기)
3. **🚀 변동성 돌파 전략**: 래리 윌리엄스 돌파 종목 표시 (접기/펼치기)
4. **💥 볼린저 밴드 스퀴즈**: 변동성 축소 후 폭발 직전 종목 표시 (접기/펼치기)
5. **📊 MFI 다이버전스**: 추세 반전 신호 종목 표시 (접기/펼치기)
6. **💰 장기 배당 투자**: 10년 관점 배당주 분석 (접기/펼치기)
7. **Price Chart**: 개별 종목 캔들차트 + 거래량 (1D~All 범위 선택)
8. **전체 종목 (점수순)**: S, A, B, C, D 등급별 전체 종목 목록

### 사용 방법
- 추천 종목 클릭 시 해당 종목 차트 자동 표시
- "Run Analysis" 버튼으로 최신 분석 백그라운드 실행
- 차트 범위 선택 (1D, 1W, 1M, 3M, 6M, 1Y, 5Y, All)
- 전략 섹션 접기/펼치기로 화면 정리
- 각 전략의 ? 아이콘에 마우스를 올리면 상세 설명 표시

## 🎯 투자 등급 시스템

### 등급 기준 (0-100점)

| 등급 | 점수 | 설명 |
|------|------|------|
| **S** | 80-100 | 강력 매수 (Strong Buy) |
| **A** | 70-79 | 매수 (Buy) |
| **B** | 60-69 | 보유 (Hold) |
| **C** | 50-59 | 주의 (Caution) |
| **D** | 0-49 | 회피 (Avoid) |

### 점수 구성 (100점 만점)
- **Wave Stage (40%)**: 파동 단계 점수
  - Wave 1 (매집): 8점
  - Wave 3 초기 (상승): 9점
  - Wave 3 강세 (과열): 7점
  - Wave 5 (분산): 3점

- **Supply/Demand (30%)**: 수급 점수
  - Strong Demand: 8점
  - Balanced: 5점
  - Strong Supply: 3점

- **Technical Indicators (30%)**:
  - RSI (0-10점): 40-70 최적
  - MACD (0-10점): 골든크로스 시 만점
  - Price Trend (0-10점): 상승 추세 시 높은 점수

## 🔄 Wave Theory 파동 분석

### 파동 단계
1. **Wave 1 (Accumulation)**: 바닥권 매집 단계
   - 특징: RSI 30-40, MACD 골든크로스, 거래량 증가
   - 투자: 매수 적기

2. **Wave 3 (Markup)**: 본격 상승 단계
   - 특징: 이평선 정배열, RSI 50-70, 강한 상승세
   - 투자: 강력 매수

3. **Wave 5 (Distribution)**: 고점권 분산 단계
   - 특징: RSI 75+, MACD 데드크로스, 과열
   - 투자: 매도 고려

4. **Wave 2/4 (Correction)**: 조정 단계
   - 특징: 하락 추세, RSI 50 이하
   - 투자: 관망

## 🎯 매매 전략

### 1. RSI 눌림목 전략 (Pullback Trading)
상승 추세 종목의 일시적 조정 시 매수하는 전략

**매수 조건**:
- ✅ 20일선 & 60일선 모두 상승 중 (추세 확인)
- ✅ 이동평균선 정배열 (MA20 > MA60 > MA120)
- ✅ RSI ≤ 50 (과매도 상태)
- ✅ 20일선 또는 60일선 근처 지지
- ✅ 최근 10일 하락폭 < -15% (추세전환 방지)
- ✅ MACD 양수 유지

**장점**:
- 추세가 유지되는 종목만 선별
- 손익비가 우수 (저점 매수)

**단점**:
- 눌림목으로 착각한 하락 추세 전환 위험
- → **다중 필터링**으로 방지!

**매수 강도 (0-10)**:
- 8-10점: 🟢 즉시 매수 검토
- 6-7점: 🟡 관심 종목
- 3-5점: 🟠 관망

### 2. 변동성 돌파 전략 (Larry Williams Volatility Breakout)
전일 변동폭을 활용한 모멘텀 매수 전략

**매수 공식**:
```
목표가 = 당일 시가 + (전일 변동폭 × 0.5)
매수 조건: 현재가 > 목표가
```

**매수 조건**:
- ✅ 현재가가 목표가 돌파
- ✅ 20일 평균 변동성 ≥ 1.5% (횡보장 제외)
- ✅ 20일 추세 ±3% 이상 (명확한 추세)
- ✅ 상승 돌파만 고려 (하락 돌파 제외)
- ✅ 거래량 평균 이상
- ✅ RSI < 80 (과열 아님)

**장점**:
- 강한 모멘텀 발생 시에만 진입
- 하락장에서 방어력 우수
- 시스템 트레이딩에 최적화

**단점**:
- 횡보장에서 휩소(whipsaw) 발생 가능
- → **변동성 & 추세 필터링**으로 최소화!

**돌파 강도 (0-10)**:
- 8-10점: 🟢 강력한 돌파
- 6-7점: 🟡 돌파 진행 중
- 3-5점: 🟠 돌파 임박

### 3. 볼린저 밴드 스퀴즈 전략 (Bollinger Squeeze)
변동성 축소 구간에서 대세 돌파 직전을 포착하는 전략

**핵심 개념**:
- 볼린저 밴드 폭이 좁아지면 변동성 축소
- 축소 후 큰 폭의 상승/하락 발생
- 방향성 돌파 대기

**매수 조건**:
- ✅ 밴드폭이 하위 20% 이내 (극강 스퀴즈)
- ✅ 상단 근접 (90% 이상)
- ✅ MACD 양호
- ✅ RSI 적정 범위 (50-70)

**장점**:
- 대세 상승/하락 직전 포착
- 높은 수익률 기대

**단점**:
- 돌파 방향 예측 어려움
- → **방향 확인 후 진입** 권장!

**스퀴즈 강도 (0-10)**:
- 8-10점: 🟢 극강 스퀴즈 (폭발 임박)
- 6-7점: 🟡 강한 스퀴즈
- 3-5점: 🟠 스퀴즈 진행 중

### 4. MFI 다이버전스 전략 (MFI Divergence)
가격과 자금흐름 지표의 괴리로 추세 반전을 포착하는 전략

**핵심 개념**:
- 가격 하락 + MFI 상승 = 상승 다이버전스
- 자금 유입 감지로 추세 반전 예측
- 과매도 구간에서 효과적

**매수 신호**:
- ✅ 가격 하락 중
- ✅ MFI 상승 중 (자금 유입)
- ✅ MFI 과매도 구간 (≤30)
- ✅ MFI 반등 확인
- ✅ RSI 저점 (≤40)

**장점**:
- 추세 반전 조기 포착
- 자금 흐름 기반 (더 신뢰성 있음)

**단점**:
- 하락 추세 지속 가능성
- → **다이버전스 강도 확인** 필수!

**다이버전스 강도 (0-10)**:
- 8-10점: 🟢 강력한 반전 신호
- 6-7점: 🟡 반전 가능성
- 3-5점: 🟠 관찰 필요

### 5. 배당주 장기투자 전략 (Dividend Investment)
10년 이상 장기 관점에서 안정적인 배당 수익을 추구하는 전략

**핵심 지표**:
- **배당수익률**: 현재 주가 대비 연간 배당금 비율
- **배당성장률**: 과거 10년간 배당금 CAGR
- **배당 지속성**: 연속 배당 지급 년수
- **배당성향**: 순이익 중 배당 비율 (30-60% 건전)

**투자 조건**:
- ✅ 배당수익률 3% 이상
- ✅ 배당성장률 5% 이상
- ✅ 10년 이상 배당 지속
- ✅ 배당성향 30-60% (지속 가능성)

**배당 등급**:
- 🏆 **배당귀족** (80-100점): 지속적 배당 증가
- 💎 **우량배당주** (70-79점): 높은 배당수익률
- 🌟 **안정배당주** (60-69점): 꾸준한 배당
- 📈 **일반배당주** (50-59점): 일반 수준
- 📉 **저배당주** (0-49점): 낮은 배당

**장점**:
- 안정적 현금흐름 확보
- 배당 재투자로 복리 효과
- 시장 변동성에 덜 민감

**투자 전략**:
- 10년 이상 장기 보유
- 분기별 배당금으로 재투자
- 배당귀족 위주 포트폴리오 구성

**장기투자 적합도 (0-10)**:
- 8-10점: ★★★★★★★★★★ 최상
- 5-7점: ★★★★★ 양호
- 0-4점: ★ 부적합

## 📈 기술적 지표

### 이동평균선 (Moving Averages)
- MA5: 초단기 추세
- MA20: 단기 추세
- MA60: 중기 추세
- MA120: 장기 추세

### RSI (Relative Strength Index)
- 70 이상: 과매수 (Overbought)
- 30 이하: 과매도 (Oversold)
- 40-70: 최적 매수 구간

### MACD
- 골든크로스: 매수 신호
- 데드크로스: 매도 신호

## 🔔 일일 운영 가이드

### 매일 장 마감 후 실행
```bash
# 1. 데이터 업데이트 (5분)
python create_complete_daily_prices.py

# 2. 기본 분석 실행 (2분)
python analysis2.py

# 3. 배당 분석 실행 (선택, 주 1회 권장, 5분)
python dividend_analysis.py

# 4. 성과 추적 (1분)
python track_performance.py
```

### 자동화 (Windows Task Scheduler / Cron)
```bash
# Windows (배치 파일 생성)
daily_update.bat:
cd C:\hobbie\dev\ai_jusic
venv\Scripts\activate
python create_complete_daily_prices.py
python analysis2.py
python track_performance.py

# weekly_dividend.bat (주 1회 실행)
cd C:\hobbie\dev\ai_jusic
venv\Scripts\activate
python dividend_analysis.py
```

## ⚠️ 주의사항

1. **투자 책임**: 이 시스템은 참고용이며, 투자 결정은 본인 책임입니다
2. **데이터 정확성**: Yahoo Finance 데이터의 지연 및 오류 가능성 있음
3. **백테스팅**: 실전 투자 전 충분한 백테스팅 권장
4. **리스크 관리**: 분산 투자 및 손절 전략 필수

## 🛠️ 커스터마이징

### 분석 파라미터 조정
`analysis2.py` 파일의 상단 설정:

```python
# Wave Theory Parameters
WAVE_PERIODS = {
    'short': 20,   # 단기 파동 (조정 가능)
    'medium': 60,  # 중기 파동
    'long': 120    # 장기 파동
}
```

### 종목 리스트 확장
`create_complete_daily_prices.py`의 `sample_tickers` 딕셔너리에 종목 추가

### 투자 등급 기준 변경
`analysis2.py`의 `assign_investment_grade()` 함수 수정

## 📚 추가 기능 (향후 개발)

- [x] **RSI 눌림목 매수 전략** ✅ 구현 완료
- [x] **변동성 돌파 전략 (래리 윌리엄스)** ✅ 구현 완료
- [x] **볼린저 밴드 스퀴즈 전략** ✅ 구현 완료
- [x] **MFI 다이버전스 전략** ✅ 구현 완료
- [x] **배당주 장기투자 분석** ✅ 구현 완료
- [ ] 실시간 데이터 업데이트
- [ ] Telegram/Email 알림
- [ ] 백테스팅 모듈
- [ ] 포트폴리오 관리
- [ ] 자동 매매 연동 (키움 API)
- [ ] 뉴스 감성 분석
- [ ] AI 기반 예측 모델
- [ ] 듀얼 모멘텀 전략 (Dual Momentum)

## 🤝 기여

버그 리포트 및 기능 제안은 Issue로 등록해주세요.

## 📄 라이센스

이 프로젝트는 교육 및 개인 용도로 자유롭게 사용 가능합니다.

---

**Made with ❤️ for Korean Stock Market Investors**
