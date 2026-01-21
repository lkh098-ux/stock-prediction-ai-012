"""
퀀트 주가 예측 시스템 - 예측 API 라우터
LSTM 모델 학습 및 예측
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional
from ..services.predictor import PredictionService
from ..models.schemas import (
    TrainRequest, TrainResponse,
    PredictRequest, PredictResponse,
    MacroIndicators, SahmRuleResponse
)
from ..config import settings

router = APIRouter(prefix="/predictions", tags=["예측"])

# 예측 서비스 인스턴스
prediction_service = PredictionService()


@router.post("/train", response_model=TrainResponse)
async def train_model(request: TrainRequest, background_tasks: BackgroundTasks):
    """
    LSTM 모델 학습
    
    - **ticker**: 종목 티커 (예: AAPL, TSLA, ^GSPC)
    - **retrain**: True면 기존 모델 무시하고 재학습
    """
    try:
        # 학습 수행 (동기적으로)
        result = prediction_service.train_model(request.ticker.upper(), request.retrain)
        
        if "error" in result:
            return TrainResponse(
                ticker=request.ticker.upper(),
                status="failed",
                error=result["error"]
            )
        
        return TrainResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict", response_model=PredictResponse)
async def predict_stock(request: PredictRequest):
    """
    주가 예측 수행
    
    - **ticker**: 종목 티커
    - **horizon**: 예측 기간 (1~30일, 기본값: 5)
    """
    try:
        result = prediction_service.predict(request.ticker.upper(), request.horizon)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        # 인사이트 생성
        insight = prediction_service.generate_insight(request.ticker.upper(), result)
        result["insight"] = insight
        
        return PredictResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/macro", response_model=MacroIndicators)
async def get_macro_indicators():
    """현재 거시경제 지표 조회"""
    try:
        if not prediction_service.data_collector.fred:
            raise HTTPException(
                status_code=400, 
                detail="FRED API 키가 설정되지 않았습니다. 설정에서 API 키를 입력해주세요."
            )
        
        indicators = prediction_service.data_collector.get_latest_macro_values()
        return MacroIndicators(**indicators)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sahm-rule", response_model=SahmRuleResponse)
async def get_sahm_rule():
    """사함의 법칙 (경기침체 신호) 확인"""
    try:
        result = prediction_service.data_collector.calculate_sahm_rule()
        return SahmRuleResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/{ticker}")
async def full_analysis(ticker: str, horizon: int = 5):
    """
    종합 분석 (학습 + 예측)
    
    모델이 없으면 학습 후 예측, 있으면 바로 예측
    """
    try:
        # 먼저 예측 시도
        result = prediction_service.predict(ticker.upper(), horizon)
        
        # 모델이 없으면 학습 후 재시도
        if "error" in result and "학습" in result["error"]:
            train_result = prediction_service.train_model(ticker.upper())
            if "error" in train_result:
                raise HTTPException(status_code=400, detail=train_result["error"])
            
            result = prediction_service.predict(ticker.upper(), horizon)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        # 인사이트 생성
        insight = prediction_service.generate_insight(ticker.upper(), result)
        result["insight"] = insight
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
