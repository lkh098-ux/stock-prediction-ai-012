"""
퀀트 주가 예측 시스템 - 예측 서비스
LSTM 모델을 활용한 주가 예측 및 인사이트 생성
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from .data_collector import DataCollector
from .technical_indicators import TechnicalIndicators
from .feature_engineer import FeatureEngineer
from ..models.lstm_model import StockLSTM, LSTMTrainer
from ..config import settings


class PredictionService:
    """주가 예측 서비스"""
    
    def __init__(self, fred_api_key: Optional[str] = None):
        self.data_collector = DataCollector(fred_api_key)
        self.tech_indicators = TechnicalIndicators()
        self.feature_engineer = FeatureEngineer()
        self.models: Dict[str, LSTMTrainer] = {}
    
    def train_model(self, ticker: str, retrain: bool = False) -> Dict[str, Any]:
        """
        특정 종목에 대한 LSTM 모델 학습
        
        Args:
            ticker: 종목 티커
            retrain: 재학습 여부
        
        Returns:
            학습 결과 딕셔너리
        """
        # 1. 데이터 수집
        print(f"[{ticker}] 데이터 수집 중...")
        stock_df = self.data_collector.get_stock_data(ticker, period="5y")
        
        if stock_df.empty:
            return {"error": f"'{ticker}' 데이터를 찾을 수 없습니다."}
        
        # 2. 기술적 지표 추가
        print(f"[{ticker}] 기술적 지표 계산 중...")
        stock_df = self.tech_indicators.add_all_indicators(stock_df)
        
        # 3. 거시경제 지표 수집 (FRED API 키가 있는 경우)
        macro_data = None
        if self.data_collector.fred:
            print(f"[{ticker}] 거시경제 지표 수집 중...")
            macro_data = self.data_collector.get_macro_indicators()
        
        # 4. 특성 준비
        print(f"[{ticker}] 특성 준비 중...")
        feature_df = self.feature_engineer.prepare_features(stock_df, macro_data)
        
        if len(feature_df) < settings.LSTM_SEQUENCE_LENGTH + 50:
            return {"error": "데이터가 충분하지 않습니다."}
        
        # 5. 시퀀스 생성
        X, y = self.feature_engineer.create_sequences(feature_df)
        
        # 6. 학습/검증 분할
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # 7. 모델 생성 및 학습
        print(f"[{ticker}] 모델 학습 시작 (입력 차원: {X.shape[2]})...")
        model = StockLSTM(input_size=X.shape[2])
        trainer = LSTMTrainer(model)
        
        # 기존 모델 로드 (재학습이 아닌 경우)
        if not retrain:
            trainer.load_model(ticker)
        
        result = trainer.train(X_train, y_train, X_val, y_val)
        
        # 8. 모델 및 스케일러 저장
        trainer.save_model(ticker)
        self.feature_engineer.save_scaler(ticker)
        
        # 캐시에 저장
        self.models[ticker] = trainer
        
        return {
            "ticker": ticker,
            "status": "success",
            "training_result": result,
            "data_points": len(feature_df),
            "features_used": len(self.feature_engineer.feature_columns)
        }
    
    def predict(
        self,
        ticker: str,
        horizon: int = 5
    ) -> Dict[str, Any]:
        """
        주가 예측 수행
        
        Args:
            ticker: 종목 티커
            horizon: 예측 기간 (일)
        
        Returns:
            예측 결과 딕셔너리
        """
        # 모델 로드
        if ticker not in self.models:
            # 스케일러 로드
            if not self.feature_engineer.load_scaler(ticker):
                return {"error": f"'{ticker}' 모델이 학습되지 않았습니다. 먼저 학습을 수행하세요."}
            
            # 모델 생성 및 로드
            model = StockLSTM(input_size=len(self.feature_engineer.feature_columns))
            trainer = LSTMTrainer(model)
            if not trainer.load_model(ticker):
                return {"error": f"'{ticker}' 모델을 찾을 수 없습니다."}
            
            self.models[ticker] = trainer
        
        trainer = self.models[ticker]
        
        # 최신 데이터 수집
        stock_df = self.data_collector.get_stock_data(ticker, period="1y")
        stock_df = self.tech_indicators.add_all_indicators(stock_df)
        
        # 거시경제 지표
        macro_data = None
        if self.data_collector.fred:
            macro_data = self.data_collector.get_macro_indicators()
        
        feature_df = self.feature_engineer.prepare_features(stock_df, macro_data)
        
        # 마지막 시퀀스로 예측
        last_sequence = feature_df[self.feature_engineer.feature_columns].values[-settings.LSTM_SEQUENCE_LENGTH:]
        last_sequence_scaled = self.feature_engineer.scaler.transform(last_sequence)
        X_pred = np.array([last_sequence_scaled])
        
        # 다중 스텝 예측 (반복적으로)
        predictions = []
        current_sequence = last_sequence_scaled.copy()
        
        for i in range(horizon):
            pred = trainer.predict(np.array([current_sequence]))
            pred_value = float(pred[0, 0])
            predictions.append(pred_value)
            
            # 다음 예측을 위해 시퀀스 업데이트
            new_row = current_sequence[-1].copy()
            new_row[0] = pred_value  # close 가격 업데이트
            current_sequence = np.vstack([current_sequence[1:], new_row])
        
        # 예측값 역변환
        predicted_prices = self.feature_engineer.inverse_transform_predictions(np.array(predictions))
        
        # 현재가 및 변동률 계산
        current_price = float(feature_df['close'].iloc[-1])
        predicted_final = float(predicted_prices[-1])
        change_pct = ((predicted_final - current_price) / current_price) * 100
        
        # 방향 결정
        if change_pct > 1:
            direction = "상승"
            recommendation = "매수"
        elif change_pct < -1:
            direction = "하락"
            recommendation = "매도"
        else:
            direction = "보합"
            recommendation = "보유"
        
        # 신뢰도 계산 (단순화)
        confidence = min(85, max(50, 70 + abs(change_pct)))
        
        return {
            "ticker": ticker,
            "current_price": round(current_price, 2),
            "predicted_prices": [round(p, 2) for p in predicted_prices],
            "predicted_final": round(predicted_final, 2),
            "change_percent": round(change_pct, 2),
            "direction": direction,
            "recommendation": recommendation,
            "confidence": round(confidence, 1),
            "horizon_days": horizon,
            "prediction_date": datetime.now().isoformat()
        }
    
    def generate_insight(self, ticker: str, prediction: Dict[str, Any]) -> str:
        """AI 인사이트 생성"""
        if "error" in prediction:
            return prediction["error"]
        
        current = prediction["current_price"]
        predicted = prediction["predicted_final"]
        change = prediction["change_percent"]
        direction = prediction["direction"]
        confidence = prediction["confidence"]
        horizon = prediction["horizon_days"]
        
        # 기술적 분석 추가
        stock_df = self.data_collector.get_stock_data(ticker, period="3mo")
        stock_df = self.tech_indicators.add_all_indicators(stock_df)
        tech_summary = self.tech_indicators.get_signal_summary(stock_df)
        
        # 인사이트 문구 생성
        insight = f"📊 **{ticker} AI 분석 리포트**\n\n"
        insight += f"AI 모델은 향후 {horizon}일 내 **{direction}**을 예측합니다.\n"
        insight += f"현재가 ${current:.2f} → 예측가 ${predicted:.2f} ({'+' if change > 0 else ''}{change:.1f}%)\n"
        insight += f"예측 신뢰도: **{confidence:.0f}%**\n\n"
        
        insight += "📈 **기술적 분석**\n"
        if tech_summary.get("rsi"):
            insight += f"- RSI: {tech_summary['rsi']['value']} ({tech_summary['rsi']['signal']})\n"
        if tech_summary.get("macd"):
            insight += f"- MACD 추세: {tech_summary['macd']['trend']}\n"
        if tech_summary.get("bollinger_bands"):
            insight += f"- 볼린저 밴드: {tech_summary['bollinger_bands']['position']}\n"
        
        # 거시경제 지표 (있는 경우)
        if self.data_collector.fred:
            macro = self.data_collector.get_latest_macro_values()
            if macro:
                insight += "\n🌍 **거시경제 지표**\n"
                if "unemployment_rate" in macro:
                    insight += f"- 실업률: {macro['unemployment_rate']:.1f}%\n"
                if "fed_funds_rate" in macro:
                    insight += f"- Fed 금리: {macro['fed_funds_rate']:.2f}%\n"
                if "cpi" in macro:
                    insight += f"- CPI: {macro['cpi']:.1f}\n"
        
        insight += f"\n💡 **AI 추천**: {prediction['recommendation']}"
        
        return insight


# 싱글톤 인스턴스
prediction_service = PredictionService()
