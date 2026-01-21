"""
퀀트 주가 예측 시스템 - 특성 공학 서비스
다변량 데이터셋 구성 및 MinMaxScaler 정규화
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, List, Optional
import pickle
import os
from ..config import settings


class FeatureEngineer:
    """LSTM 학습을 위한 특성 공학"""
    
    def __init__(self):
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.feature_columns: List[str] = []
    
    def prepare_features(
        self,
        stock_df: pd.DataFrame,
        macro_data: Optional[dict] = None,
        target_column: str = 'close'
    ) -> pd.DataFrame:
        """
        LSTM 학습용 특성 데이터 준비
        
        Args:
            stock_df: 기술적 지표가 포함된 주가 데이터
            macro_data: 거시경제 지표 딕셔너리
            target_column: 예측 대상 컬럼
        
        Returns:
            정리된 특성 데이터프레임
        """
        df = stock_df.copy()
        
        # 인덱스를 datetime으로 설정
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date')
        
        # 거시경제 지표 병합
        if macro_data:
            for name, series in macro_data.items():
                if isinstance(series, pd.Series):
                    # 일별 데이터로 리샘플링 (forward fill)
                    series = series.resample('D').ffill()
                    df[name] = series.reindex(df.index, method='ffill')
        
        # 파생 특성 추가
        df['price_change'] = df['close'].pct_change()
        df['high_low_ratio'] = df['high'] / df['low']
        df['close_open_ratio'] = df['close'] / df['open']
        df['volume_change'] = df['volume'].pct_change()
        
        # 수익률 특성
        df['return_1d'] = df['close'].pct_change(1)
        df['return_5d'] = df['close'].pct_change(5)
        df['return_20d'] = df['close'].pct_change(20)
        
        # 변동성 특성
        df['volatility_20d'] = df['return_1d'].rolling(window=20).std()
        
        # NaN 제거
        df = df.dropna()
        
        return df
    
    def select_features(self, df: pd.DataFrame) -> List[str]:
        """LSTM 학습에 사용할 특성 선택"""
        feature_cols = [
            # 가격 관련
            'close', 'open', 'high', 'low', 'volume',
            
            # 기술적 지표
            'rsi', 'macd', 'macd_signal',
            'bb_upper', 'bb_middle', 'bb_lower',
            'sma_20', 'sma_50',
            'atr',
            
            # 파생 특성
            'price_change', 'high_low_ratio', 'close_open_ratio',
            'return_1d', 'return_5d', 'volatility_20d',
        ]
        
        # 거시경제 지표 (있는 경우)
        macro_cols = ['unemployment_rate', 'cpi', 'fed_funds_rate', 'treasury_10y']
        for col in macro_cols:
            if col in df.columns:
                feature_cols.append(col)
        
        # 실제 존재하는 컬럼만 선택
        self.feature_columns = [col for col in feature_cols if col in df.columns]
        
        return self.feature_columns
    
    def create_sequences(
        self,
        df: pd.DataFrame,
        sequence_length: int = None,
        target_column: str = 'close'
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        LSTM 학습용 시퀀스 데이터 생성
        
        Args:
            df: 특성 데이터프레임
            sequence_length: 시퀀스 길이 (기본: 설정값)
            target_column: 예측 대상 컬럼
        
        Returns:
            (X, y) 시퀀스 배열
        """
        if sequence_length is None:
            sequence_length = settings.LSTM_SEQUENCE_LENGTH
        
        # 특성 선택
        if not self.feature_columns:
            self.select_features(df)
        
        # 데이터 정규화
        feature_data = df[self.feature_columns].values
        scaled_data = self.scaler.fit_transform(feature_data)
        
        # 타겟 컬럼 인덱스
        target_idx = self.feature_columns.index(target_column)
        
        # 시퀀스 생성
        X, y = [], []
        for i in range(sequence_length, len(scaled_data)):
            X.append(scaled_data[i - sequence_length:i])
            y.append(scaled_data[i, target_idx])
        
        return np.array(X), np.array(y)
    
    def inverse_transform_predictions(self, predictions: np.ndarray) -> np.ndarray:
        """예측값을 원래 스케일로 복원"""
        # 타겟 컬럼(close)만 역변환
        # scaler의 첫 번째 특성이 close라고 가정
        dummy = np.zeros((len(predictions), len(self.feature_columns)))
        dummy[:, 0] = predictions.flatten()
        
        inversed = self.scaler.inverse_transform(dummy)
        return inversed[:, 0]
    
    def save_scaler(self, ticker: str):
        """스케일러 저장"""
        path = os.path.join(settings.MODEL_SAVE_PATH, f"{ticker}_scaler.pkl")
        with open(path, 'wb') as f:
            pickle.dump({
                'scaler': self.scaler,
                'feature_columns': self.feature_columns
            }, f)
    
    def load_scaler(self, ticker: str) -> bool:
        """스케일러 로드"""
        path = os.path.join(settings.MODEL_SAVE_PATH, f"{ticker}_scaler.pkl")
        if os.path.exists(path):
            with open(path, 'rb') as f:
                data = pickle.load(f)
                self.scaler = data['scaler']
                self.feature_columns = data['feature_columns']
            return True
        return False


# 싱글톤 인스턴스
feature_engineer = FeatureEngineer()
