import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_read_root():
    """루트 엔드포인트 테스트"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"

def test_health_check():
    """헬스 체크 테스트"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_stocks_search():
    """종목 검색 테스트 (네트워크 상황에 따라 실패할 수 있음)"""
    response = client.get("/api/stocks/search", params={"q": "AAPL"})
    assert response.status_code == 200
    assert isinstance(response.json()["results"], list)
