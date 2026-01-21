"""
퀀트 주가 예측 시스템 - FastAPI 메인 앱
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .config import settings
from .database import init_db
from .routers import stocks_router, predictions_router, watchlist_router, settings_router
from .logger import logger, log_error
import traceback


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작/종료 시 실행"""
    # 시작 시
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} 시작")
    init_db()
    print("✅ 데이터베이스 초기화 완료")
    
    yield
    
    # 종료 시
    print("👋 서버 종료")


# FastAPI 앱 인스턴스
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## 🏦 퀀트 주가 예측 시스템
    
    골드만삭스 스타일의 Dual-Engine AI 주가 예측 플랫폼
    
    ### 주요 기능:
    - 📊 **주가 데이터**: yfinance를 통한 OHLCV 데이터 수집
    - 📈 **기술적 분석**: RSI, MACD, 볼린저 밴드 등
    - 🌍 **거시경제 지표**: FRED API를 통한 실업률, CPI, 금리
    - 🤖 **AI 예측**: LSTM 딥러닝 기반 주가 예측
    - ⭐ **관심 종목**: 포트폴리오 관리
    - 🔄 **자동 분석**: 매일 자동 모델 학습
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발용, 프로덕션에서는 제한 필요
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 전역 예외 처리 (Rule #7 준수)
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    log_error(f"고객 요청 처리 중 예외 발생: {request.url}", exc)
    return {
        "status": "error",
        "message": "서버 내부 에러가 발생했습니다. 로그를 확인해주세요."
    }

# 라우터 등록
app.include_router(stocks_router, prefix="/api")
app.include_router(predictions_router, prefix="/api")
app.include_router(watchlist_router, prefix="/api")
app.include_router(settings_router, prefix="/api")


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy"}
