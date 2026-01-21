"""
퀀트 주가 예측 시스템 - Pydantic 스키마
API 요청/응답 데이터 검증
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============== 주식 관련 스키마 ==============

class StockInfoResponse(BaseModel):
    """종목 정보 응답"""
    ticker: str
    name: str
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    current_price: float
    previous_close: Optional[float] = None
    fifty_two_week_high: Optional[float] = None
    fifty_two_week_low: Optional[float] = None
    currency: str = "USD"


class StockDataRequest(BaseModel):
    """주가 데이터 요청"""
    ticker: str
    period: str = "1y"  # 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y


class TechnicalIndicators(BaseModel):
    """기술적 지표"""
    rsi: Optional[dict] = None
    macd: Optional[dict] = None
    bollinger_bands: Optional[dict] = None
    moving_averages: Optional[dict] = None
    current_price: Optional[float] = None


class TradingRecommendation(BaseModel):
    """매매 추천"""
    recommendation: str  # 매수, 매도, 보유
    confidence: float
    score: int
    reasons: List[str]
    indicators: Optional[TechnicalIndicators] = None


# ============== 예측 관련 스키마 ==============

class TrainRequest(BaseModel):
    """모델 학습 요청"""
    ticker: str
    retrain: bool = False


class TrainResponse(BaseModel):
    """모델 학습 응답"""
    ticker: str
    status: str
    training_result: Optional[dict] = None
    data_points: Optional[int] = None
    features_used: Optional[int] = None
    error: Optional[str] = None


class PredictRequest(BaseModel):
    """예측 요청"""
    ticker: str
    horizon: int = Field(default=5, ge=1, le=30)  # 1~30일


class PredictResponse(BaseModel):
    """예측 응답"""
    ticker: str
    current_price: float
    predicted_prices: List[float]
    predicted_final: float
    change_percent: float
    direction: str  # 상승, 하락, 보합
    recommendation: str  # 매수, 매도, 보유
    confidence: float
    horizon_days: int
    prediction_date: str
    insight: Optional[str] = None
    error: Optional[str] = None


# ============== 관심 종목 스키마 ==============

class WatchlistItem(BaseModel):
    """관심 종목 아이템"""
    ticker: str
    name: Optional[str] = None
    asset_type: str = "stock"  # stock, index
    notes: Optional[str] = None


class WatchlistItemResponse(WatchlistItem):
    """관심 종목 응답"""
    id: int
    added_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class WatchlistWithAnalysis(WatchlistItemResponse):
    """분석 포함 관심 종목"""
    current_price: Optional[float] = None
    change_percent: Optional[float] = None
    recommendation: Optional[str] = None
    confidence: Optional[float] = None


# ============== 설정 스키마 ==============

class SettingsUpdate(BaseModel):
    """설정 업데이트"""
    fred_api_key: Optional[str] = None
    auto_analysis_enabled: Optional[bool] = None
    auto_analysis_hour: Optional[int] = Field(default=None, ge=0, le=23)
    auto_analysis_minute: Optional[int] = Field(default=None, ge=0, le=59)


class SettingsResponse(BaseModel):
    """설정 응답"""
    fred_api_key_set: bool
    auto_analysis_enabled: bool
    auto_analysis_hour: int
    auto_analysis_minute: int


# ============== 거시경제 스키마 ==============

class MacroIndicators(BaseModel):
    """거시경제 지표"""
    unemployment_rate: Optional[float] = None
    cpi: Optional[float] = None
    fed_funds_rate: Optional[float] = None
    treasury_10y: Optional[float] = None
    treasury_2y: Optional[float] = None


class SahmRuleResponse(BaseModel):
    """사함의 법칙 응답"""
    triggered: bool
    value: Optional[float] = None
    threshold: float = 0.5
    message: str
