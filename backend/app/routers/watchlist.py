"""
퀀트 주가 예측 시스템 - 관심 종목 API 라우터
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db, Watchlist
from ..services import data_collector, technical_indicators
from ..models.schemas import (
    WatchlistItem,
    WatchlistItemResponse,
    WatchlistWithAnalysis
)

router = APIRouter(prefix="/watchlist", tags=["관심종목"])


@router.get("/", response_model=List[WatchlistItemResponse])
async def get_watchlist(db: Session = Depends(get_db)):
    """관심 종목 목록 조회"""
    items = db.query(Watchlist).all()
    return items


@router.get("/with-analysis", response_model=List[WatchlistWithAnalysis])
async def get_watchlist_with_analysis(db: Session = Depends(get_db)):
    """관심 종목 목록 + 분석 정보"""
    items = db.query(Watchlist).all()
    result = []
    
    for item in items:
        analysis = {
            "id": item.id,
            "ticker": item.ticker,
            "name": item.name,
            "asset_type": item.asset_type,
            "notes": item.notes,
            "added_at": item.added_at,
            "current_price": None,
            "change_percent": None,
            "recommendation": None,
            "confidence": None
        }
        
        try:
            # 현재가 조회
            info = data_collector.get_stock_info(item.ticker)
            current = info.get("current_price", 0)
            previous = info.get("previous_close", 0)
            
            if current and previous:
                change = ((current - previous) / previous) * 100
                analysis["current_price"] = round(current, 2)
                analysis["change_percent"] = round(change, 2)
            
            # 매매 추천
            df = data_collector.get_stock_data(item.ticker, period="3mo")
            df = technical_indicators.add_all_indicators(df)
            rec = technical_indicators.get_trading_recommendation(df)
            
            analysis["recommendation"] = rec.get("recommendation")
            analysis["confidence"] = rec.get("confidence")
        except Exception as e:
            print(f"분석 실패 ({item.ticker}): {e}")
        
        result.append(WatchlistWithAnalysis(**analysis))
    
    return result


@router.post("/", response_model=WatchlistItemResponse)
async def add_to_watchlist(item: WatchlistItem, db: Session = Depends(get_db)):
    """관심 종목 추가"""
    # 중복 확인
    existing = db.query(Watchlist).filter(Watchlist.ticker == item.ticker.upper()).first()
    if existing:
        raise HTTPException(status_code=400, detail="이미 등록된 종목입니다.")
    
    # 종목 유효성 확인
    try:
        info = data_collector.get_stock_info(item.ticker.upper())
        name = info.get("name", item.name or item.ticker.upper())
    except:
        name = item.name or item.ticker.upper()
    
    # 저장
    db_item = Watchlist(
        ticker=item.ticker.upper(),
        name=name,
        asset_type=item.asset_type,
        notes=item.notes
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return db_item


@router.delete("/{ticker}")
async def remove_from_watchlist(ticker: str, db: Session = Depends(get_db)):
    """관심 종목 삭제"""
    item = db.query(Watchlist).filter(Watchlist.ticker == ticker.upper()).first()
    if not item:
        raise HTTPException(status_code=404, detail="종목을 찾을 수 없습니다.")
    
    db.delete(item)
    db.commit()
    
    return {"message": f"{ticker.upper()} 종목이 삭제되었습니다."}


@router.put("/{ticker}")
async def update_watchlist_item(
    ticker: str, 
    update: WatchlistItem, 
    db: Session = Depends(get_db)
):
    """관심 종목 수정"""
    item = db.query(Watchlist).filter(Watchlist.ticker == ticker.upper()).first()
    if not item:
        raise HTTPException(status_code=404, detail="종목을 찾을 수 없습니다.")
    
    if update.name:
        item.name = update.name
    if update.notes is not None:
        item.notes = update.notes
    if update.asset_type:
        item.asset_type = update.asset_type
    
    db.commit()
    db.refresh(item)
    
    return item
