"""
퀀트 주가 예측 시스템 - 주식 API 라우터
주가 데이터 및 기술적 지표 조회
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from ..services import data_collector, technical_indicators
from ..models.schemas import (
    StockInfoResponse, 
    TechnicalIndicators as TechIndicatorsSchema,
    TradingRecommendation
)

router = APIRouter(prefix="/stocks", tags=["주식"])


@router.get("/{ticker}/info", response_model=StockInfoResponse)
async def get_stock_info(ticker: str):
    """종목 기본 정보 조회"""
    try:
        info = data_collector.get_stock_info(ticker.upper())
        return info
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"종목을 찾을 수 없습니다: {str(e)}")


@router.get("/{ticker}/data")
async def get_stock_data(
    ticker: str,
    period: str = Query(default="1y", description="기간 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y)")
):
    """주가 데이터 조회 (OHLCV + 기술적 지표)"""
    try:
        # 주가 데이터 수집
        df = data_collector.get_stock_data(ticker.upper(), period=period)
        
        if df.empty:
            raise HTTPException(status_code=404, detail="데이터를 찾을 수 없습니다.")
        
        # 기술적 지표 추가
        df = technical_indicators.add_all_indicators(df)
        
        # NaN을 None으로 변환
        df = df.where(df.notnull(), None)
        
        # JSON 직렬화를 위해 datetime 변환
        if 'date' in df.columns:
            df['date'] = df['date'].astype(str)
        
        return {
            "ticker": ticker.upper(),
            "period": period,
            "data_count": len(df),
            "data": df.to_dict(orient="records")
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}/technical", response_model=TechIndicatorsSchema)
async def get_technical_indicators(ticker: str):
    """현재 기술적 지표 요약"""
    try:
        df = data_collector.get_stock_data(ticker.upper(), period="3mo")
        df = technical_indicators.add_all_indicators(df)
        summary = technical_indicators.get_signal_summary(df)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}/recommendation", response_model=TradingRecommendation)
async def get_trading_recommendation(ticker: str):
    """기술적 지표 기반 매매 추천"""
    try:
        df = data_collector.get_stock_data(ticker.upper(), period="3mo")
        df = technical_indicators.add_all_indicators(df)
        recommendation = technical_indicators.get_trading_recommendation(df)
        return recommendation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_stocks(q: str = Query(..., description="검색어 (티커 또는 종목명)")):
    """종목 검색"""
    try:
        results = data_collector.search_tickers(q)
        return {"query": q, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
