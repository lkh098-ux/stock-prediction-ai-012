# 🏦 퀀트 주가 예측 시스템 (Quant Stock Prediction System)

골드만삭스 스타일의 Dual-Engine AI 주가 예측 플랫폼

## 🚀 빠른 시작

### 1. 백엔드 설정

```powershell
cd backend

# 가상환경 생성 (권장)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
uvicorn app.main:app --reload --port 8000
```

### 2. 프론트엔드 설정

```powershell
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

### 3. 접속

- **프론트엔드**: http://localhost:3000
- **API 문서 (Swagger)**: http://localhost:8000/docs

---

## 📋 기능

| 기능 | 설명 |
|------|------|
| 📊 **거시경제 분석** | FRED API를 통한 실업률, CPI, 금리 모니터링 |
| 📈 **기술적 분석** | RSI, MACD, 볼린저 밴드 자동 계산 |
| 🤖 **AI 예측** | LSTM 딥러닝 기반 주가 예측 |
| ⭐ **관심 종목** | 포트폴리오 관리 및 실시간 분석 |
| 🔄 **자동 분석** | 매일 자동 모델 학습 스케줄링 |

---

## 📁 프로젝트 구조

```
stock-prediction/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 앱
│   │   ├── config.py            # 설정
│   │   ├── database.py          # SQLite DB
│   │   ├── models/
│   │   │   ├── lstm_model.py    # LSTM 모델
│   │   │   └── schemas.py       # Pydantic 스키마
│   │   ├── services/
│   │   │   ├── data_collector.py     # 데이터 수집
│   │   │   ├── technical_indicators.py # 기술적 지표
│   │   │   ├── feature_engineer.py   # 특성 공학
│   │   │   └── predictor.py          # 예측 서비스
│   │   └── routers/
│   │       ├── stocks.py        # 주식 API
│   │       ├── predictions.py   # 예측 API
│   │       ├── watchlist.py     # 관심종목 API
│   │       └── settings.py      # 설정 API
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # 메인 앱
│   │   ├── components/
│   │   │   ├── Dashboard/       # 대시보드 컴포넌트
│   │   │   ├── Search/          # 검색 컴포넌트
│   │   │   ├── Watchlist/       # 관심종목 컴포넌트
│   │   │   └── Settings/        # 설정 모달
│   │   └── services/
│   │       └── api.js           # API 클라이언트
│   └── package.json
└── README.md
```

---

## ⚙️ 설정

### FRED API 키 (거시경제 지표용)

1. https://fred.stlouisfed.org/docs/api/api_key.html 에서 무료 API 키 발급
2. 대시보드 우측 상단 ⚙️ 설정 버튼 클릭
3. FRED API 키 입력 및 저장

### 자동/수동 분석 설정

- **수동 학습**: "지금 분석 실행" 버튼으로 즉시 분석
- **자동 학습**: 설정된 시간에 매일 자동으로 관심 종목 분석

---

## 🎯 사용 방법

1. **종목 검색**: 상단 검색창에 티커 입력 (예: AAPL, TSLA, ^GSPC)
2. **AI 분석**: "🤖 AI 분석" 버튼 클릭 (첫 분석 시 모델 학습 포함)
3. **관심 종목 추가**: ⭐ 추가 버튼으로 관심 종목 등록
4. **결과 확인**: 차트, 기술적 지표, AI 인사이트 확인

---

## 📊 지원 종목/지수

### 개별 종목
- 미국 주식: AAPL, MSFT, GOOGL, NVDA, TSLA 등

### 시장 지수
- S&P 500: ^GSPC
- NASDAQ: ^IXIC
- Dow Jones: ^DJI
