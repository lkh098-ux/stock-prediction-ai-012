"""
퀀트 주가 예측 시스템 - 설정 API 라우터
FRED API 키, 스케줄러 설정
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from typing import Optional
from ..database import get_db, AppSettings
from ..services.predictor import PredictionService
from ..models.schemas import SettingsUpdate, SettingsResponse
from ..config import settings

router = APIRouter(prefix="/settings", tags=["설정"])

# 스케줄러 인스턴스
scheduler: Optional[BackgroundScheduler] = None
prediction_service: Optional[PredictionService] = None


def get_setting(db: Session, key: str) -> Optional[str]:
    """설정값 조회"""
    item = db.query(AppSettings).filter(AppSettings.key == key).first()
    return item.value if item else None


def set_setting(db: Session, key: str, value: str):
    """설정값 저장"""
    item = db.query(AppSettings).filter(AppSettings.key == key).first()
    if item:
        item.value = value
        item.updated_at = datetime.utcnow()
    else:
        item = AppSettings(key=key, value=value)
        db.add(item)
    db.commit()


def daily_analysis_job():
    """매일 자동 분석 작업"""
    print(f"[{datetime.now()}] 자동 분석 시작...")
    
    from ..database import SessionLocal
    db = SessionLocal()
    
    try:
        # 관심 종목 조회
        from ..database import Watchlist
        items = db.query(Watchlist).all()
        
        for item in items:
            try:
                print(f"  분석 중: {item.ticker}")
                if prediction_service:
                    prediction_service.train_model(item.ticker, retrain=False)
            except Exception as e:
                print(f"  {item.ticker} 분석 실패: {e}")
        
        print(f"[{datetime.now()}] 자동 분석 완료")
    finally:
        db.close()


def start_scheduler(hour: int, minute: int):
    """스케줄러 시작"""
    global scheduler
    
    if scheduler:
        scheduler.shutdown()
    
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        daily_analysis_job,
        trigger=CronTrigger(hour=hour, minute=minute),
        id="daily_analysis",
        replace_existing=True
    )
    scheduler.start()
    print(f"스케줄러 시작: 매일 {hour:02d}:{minute:02d}에 자동 분석 실행")


def stop_scheduler():
    """스케줄러 중지"""
    global scheduler
    if scheduler:
        scheduler.shutdown()
        scheduler = None
        print("스케줄러 중지됨")


@router.get("/", response_model=SettingsResponse)
async def get_settings(db: Session = Depends(get_db)):
    """현재 설정 조회"""
    fred_key = get_setting(db, "fred_api_key")
    auto_enabled = get_setting(db, "auto_analysis_enabled") == "true"
    auto_hour = int(get_setting(db, "auto_analysis_hour") or settings.AUTO_ANALYSIS_HOUR)
    auto_minute = int(get_setting(db, "auto_analysis_minute") or settings.AUTO_ANALYSIS_MINUTE)
    
    return SettingsResponse(
        fred_api_key_set=bool(fred_key),
        auto_analysis_enabled=auto_enabled,
        auto_analysis_hour=auto_hour,
        auto_analysis_minute=auto_minute
    )


@router.put("/")
async def update_settings(update: SettingsUpdate, db: Session = Depends(get_db)):
    """설정 업데이트"""
    global prediction_service
    
    messages = []
    
    # FRED API 키 업데이트
    if update.fred_api_key is not None:
        set_setting(db, "fred_api_key", update.fred_api_key)
        
        # 예측 서비스에 새 API 키 적용
        prediction_service = PredictionService(fred_api_key=update.fred_api_key)
        messages.append("FRED API 키가 업데이트되었습니다.")
    
    # 자동 분석 설정 업데이트
    if update.auto_analysis_hour is not None:
        set_setting(db, "auto_analysis_hour", str(update.auto_analysis_hour))
    
    if update.auto_analysis_minute is not None:
        set_setting(db, "auto_analysis_minute", str(update.auto_analysis_minute))
    
    if update.auto_analysis_enabled is not None:
        set_setting(db, "auto_analysis_enabled", str(update.auto_analysis_enabled).lower())
        
        if update.auto_analysis_enabled:
            hour = update.auto_analysis_hour or int(get_setting(db, "auto_analysis_hour") or settings.AUTO_ANALYSIS_HOUR)
            minute = update.auto_analysis_minute or int(get_setting(db, "auto_analysis_minute") or settings.AUTO_ANALYSIS_MINUTE)
            start_scheduler(hour, minute)
            messages.append(f"자동 분석이 활성화되었습니다. (매일 {hour:02d}:{minute:02d})")
        else:
            stop_scheduler()
            messages.append("자동 분석이 비활성화되었습니다.")
    
    return {"message": " ".join(messages) if messages else "설정이 업데이트되었습니다."}


@router.post("/run-analysis")
async def run_analysis_now(db: Session = Depends(get_db)):
    """지금 즉시 분석 실행 (수동)"""
    try:
        # 관심 종목 조회
        from ..database import Watchlist
        items = db.query(Watchlist).all()
        
        if not items:
            return {"message": "관심 종목이 없습니다. 먼저 종목을 추가해주세요."}
        
        results = []
        for item in items:
            try:
                if prediction_service:
                    result = prediction_service.train_model(item.ticker, retrain=False)
                    results.append({"ticker": item.ticker, "status": "success"})
                else:
                    results.append({"ticker": item.ticker, "status": "service_not_ready"})
            except Exception as e:
                results.append({"ticker": item.ticker, "status": "failed", "error": str(e)})
        
        return {
            "message": "분석이 완료되었습니다.",
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/scheduler-status")
async def get_scheduler_status():
    """스케줄러 상태 확인"""
    if scheduler and scheduler.running:
        jobs = scheduler.get_jobs()
        return {
            "running": True,
            "jobs": [
                {
                    "id": job.id,
                    "next_run": str(job.next_run_time)
                }
                for job in jobs
            ]
        }
    return {"running": False, "jobs": []}
