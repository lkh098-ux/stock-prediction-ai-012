"""
퀀트 주가 예측 시스템 - 데이터 수집 서비스
yfinance 및 FRED API를 통한 주가/경제지표 수집
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from fredapi import Fred
from ..config import settings


class DataCollector:
    """주가 및 경제지표 데이터 수집기"""
    
    def __init__(self, fred_api_key: Optional[str] = None):
        self.fred_api_key = fred_api_key or settings.FRED_API_KEY
        self._fred = None
    
    @property
    def fred(self) -> Optional[Fred]:
        """FRED API 클라이언트 (지연 초기화)"""
        if self._fred is None and self.fred_api_key:
            self._fred = Fred(api_key=self.fred_api_key)
        return self._fred
    
    def get_stock_data(
        self, 
        ticker: str, 
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        period: str = "2y"
    ) -> pd.DataFrame:
        """
        yfinance를 통한 주가 데이터 수집
        
        Args:
            ticker: 종목 티커 (예: AAPL, TSLA, ^GSPC)
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            period: 기간 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        
        Returns:
            OHLCV 데이터프레임
        """
        stock = yf.Ticker(ticker)
        
        if start_date and end_date:
            df = stock.history(start=start_date, end=end_date)
        else:
            df = stock.history(period=period)
        
        # 컬럼명 정리
        df = df.reset_index()
        df.columns = [col.lower().replace(' ', '_') for col in df.columns]
        
        return df
    
    def get_stock_info(self, ticker: str) -> Dict[str, Any]:
        """종목 기본 정보 조회"""
        stock = yf.Ticker(ticker)
        info = stock.info
        
        return {
            "ticker": ticker,
            "name": info.get("longName", info.get("shortName", ticker)),
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "market_cap": info.get("marketCap", 0),
            "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
            "previous_close": info.get("previousClose", 0),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh", 0),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow", 0),
            "currency": info.get("currency", "USD"),
        }
    
    def get_macro_indicators(self) -> Dict[str, pd.Series]:
        """
        FRED API를 통한 거시경제 지표 수집
        
        Returns:
            경제지표 딕셔너리 {지표명: 시계열 데이터}
        """
        if not self.fred:
            return {}
        
        indicators = {}
        
        # 주요 경제지표 코드
        macro_series = {
            "unemployment_rate": "UNRATE",      # 실업률
            "cpi": "CPIAUCSL",                  # 소비자물가지수
            "fed_funds_rate": "FEDFUNDS",       # 연준 기준금리
            "treasury_10y": "DGS10",            # 10년 국채 금리
            "treasury_2y": "DGS2",              # 2년 국채 금리
        }
        
        for name, series_id in macro_series.items():
            try:
                data = self.fred.get_series(
                    series_id,
                    observation_start=(datetime.now() - timedelta(days=365*3)).strftime("%Y-%m-%d")
                )
                indicators[name] = data
            except Exception as e:
                print(f"FRED 데이터 수집 실패 ({name}): {e}")
        
        return indicators
    
    def get_latest_macro_values(self) -> Dict[str, float]:
        """최신 거시경제 지표값 조회"""
        indicators = self.get_macro_indicators()
        
        latest = {}
        for name, series in indicators.items():
            if len(series) > 0:
                latest[name] = float(series.dropna().iloc[-1])
        
        return latest
    
    def calculate_sahm_rule(self) -> Dict[str, Any]:
        """
        사함의 법칙(Sahm Rule) 계산
        실업률 3개월 이동평균이 12개월 최저치에서 0.5%p 이상 상승 시 경기침체 신호
        """
        if not self.fred:
            return {"triggered": False, "message": "FRED API 키가 설정되지 않았습니다."}
        
        try:
            unemployment = self.fred.get_series("UNRATE")
            
            # 3개월 이동평균
            ma_3m = unemployment.rolling(window=3).mean()
            
            # 12개월 최저치
            min_12m = unemployment.rolling(window=12).min()
            
            # 사함 지표 계산
            sahm_indicator = ma_3m - min_12m
            current_value = float(sahm_indicator.dropna().iloc[-1])
            
            return {
                "triggered": current_value >= 0.5,
                "value": round(current_value, 2),
                "threshold": 0.5,
                "message": "⚠️ 경기침체 신호 감지!" if current_value >= 0.5 else "✅ 정상 범위"
            }
        except Exception as e:
            return {"triggered": False, "message": f"계산 실패: {e}"}
    
    def search_tickers(self, query: str) -> List[Dict[str, str]]:
        """종목 검색"""
        try:
            # yfinance의 검색 기능 활용
            tickers = yf.Tickers(query)
            results = []
            
            # 직접 티커로 조회 시도
            try:
                stock = yf.Ticker(query.upper())
                info = stock.info
                if info.get("regularMarketPrice"):
                    results.append({
                        "ticker": query.upper(),
                        "name": info.get("longName", info.get("shortName", query)),
                        "type": "index" if query.startswith("^") else "stock"
                    })
            except:
                pass
            
            return results
        except Exception as e:
            return []


# 싱글톤 인스턴스
data_collector = DataCollector()
