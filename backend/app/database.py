"""
퀀트 주가 예측 시스템 - 데이터베이스 설정
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from .config import settings

# SQLite 엔진 생성
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite용
)

# 세션 팩토리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base 클래스
Base = declarative_base()


class Watchlist(Base):
    """관심 종목 테이블"""
    __tablename__ = "watchlist"
    
    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(100))
    asset_type = Column(String(20), default="stock")  # stock, index
    added_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)


class AppSettings(Base):
    """앱 설정 테이블"""
    __tablename__ = "app_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PredictionHistory(Base):
    """예측 기록 테이블"""
    __tablename__ = "prediction_history"
    
    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), index=True, nullable=False)
    prediction_date = Column(DateTime, default=datetime.utcnow)
    target_date = Column(DateTime)
    predicted_price = Column(Float)
    actual_price = Column(Float, nullable=True)
    confidence = Column(Float)
    direction = Column(String(10))  # up, down, hold
    insight = Column(Text)


# 데이터베이스 테이블 생성
def init_db():
    Base.metadata.create_all(bind=engine)


# 의존성 주입용
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
