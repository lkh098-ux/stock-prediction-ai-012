"""
퀀트 주가 예측 시스템 - 설정 관리
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # 앱 정보
    APP_NAME: str = "Quant Stock Prediction System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 데이터베이스
    DATABASE_URL: str = "sqlite:///./stock_prediction.db"
    
    # FRED API (사용자 입력)
    FRED_API_KEY: Optional[str] = None
    
    # 스케줄러 설정
    AUTO_ANALYSIS_ENABLED: bool = False
    AUTO_ANALYSIS_HOUR: int = 8  # 오전 8시
    AUTO_ANALYSIS_MINUTE: int = 0
    
    # LSTM 모델 설정
    LSTM_SEQUENCE_LENGTH: int = 60  # 60일 시퀀스
    LSTM_HIDDEN_SIZE: int = 64
    LSTM_NUM_LAYERS: int = 2
    LSTM_EPOCHS: int = 100
    LSTM_BATCH_SIZE: int = 32
    LSTM_LEARNING_RATE: float = 0.001
    
    # 모델 저장 경로
    MODEL_SAVE_PATH: str = "./models"
    
    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()

# 모델 저장 디렉토리 생성
os.makedirs(settings.MODEL_SAVE_PATH, exist_ok=True)
