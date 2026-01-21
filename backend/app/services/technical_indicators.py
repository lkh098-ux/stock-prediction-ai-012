import pandas as pd
import numpy as np
from typing import Dict, Any


class TechnicalIndicators:
    """기술적 지표 계산기 (Pure Pandas/Numpy 구현)"""
    
    @staticmethod
    def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        모든 기술적 지표를 데이터프레임에 추가 (의존성 최소화)
        """
        df = df.copy()
        df.columns = [col.lower() for col in df.columns]
        
        # 1. RSI (상대강도지수) - 14일 기준
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # 2. MACD
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']
        
        # 3. 볼린저 밴드 - 20일 기준
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (std * 2)
        df['bb_lower'] = df['bb_middle'] - (std * 2)
        df['bb_bandwidth'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        
        # 4. 이동평균선
        df['sma_20'] = df['close'].rolling(window=20).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        df['sma_200'] = df['close'].rolling(window=200).mean()
        df['ema_12'] = df['close'].ewm(span=12, adjust=False).mean()
        df['ema_26'] = df['close'].ewm(span=26, adjust=False).mean()
        
        # 5. 거래량 SMA
        df['volume_sma_20'] = df['volume'].rolling(window=20).mean()
        
        # 6. ATR (간략화된 구현)
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        df['atr'] = true_range.rolling(window=14).mean()
        
        return df
    
    @staticmethod
    def get_signal_summary(df: pd.DataFrame) -> Dict[str, Any]:
        """최신 기술적 지표 신호 요약"""
        if df.empty:
            return {"error": "데이터가 없습니다."}
        
        latest = df.iloc[-1]
        
        # RSI 신호
        rsi_value = latest.get('rsi')
        if pd.isna(rsi_value):
            rsi_signal = "N/A"
        elif rsi_value >= 70:
            rsi_signal = "과매수"
        elif rsi_value <= 30:
            rsi_signal = "과매도"
        else:
            rsi_signal = "중립"
        
        # MACD 신호
        macd = latest.get('macd')
        macd_signal = latest.get('macd_signal')
        if pd.isna(macd) or pd.isna(macd_signal):
            macd_trend = "N/A"
        elif macd > macd_signal:
            macd_trend = "상승"
        else:
            macd_trend = "하락"
        
        # 볼린저 밴드 위치
        close = latest.get('close', 0)
        bb_upper = latest.get('bb_upper')
        bb_lower = latest.get('bb_lower')
        bb_middle = latest.get('bb_middle')
        
        if pd.isna(bb_upper) or pd.isna(bb_lower):
            bb_position = "N/A"
        elif close >= bb_upper:
            bb_position = "상단 이탈"
        elif close <= bb_lower:
            bb_position = "하단 이탈"
        elif close >= bb_middle:
            bb_position = "중심선 위"
        else:
            bb_position = "중심선 아래"
        
        # 이동평균 크로스
        sma_20 = latest.get('sma_20')
        sma_50 = latest.get('sma_50')
        sma_200 = latest.get('sma_200')
        
        ma_signals = []
        if not pd.isna(sma_20) and not pd.isna(sma_50):
            if sma_20 > sma_50:
                ma_signals.append("단기 상승 (20>50)")
            else:
                ma_signals.append("단기 하락 (20<50)")
        
        if not pd.isna(sma_50) and not pd.isna(sma_200):
            if sma_50 > sma_200:
                ma_signals.append("골든크로스 유지")
            else:
                ma_signals.append("데드크로스 유지")
        
        return {
            "rsi": {
                "value": round(float(rsi_value), 2) if not pd.isna(rsi_value) else None,
                "signal": rsi_signal
            },
            "macd": {
                "value": round(float(macd), 4) if not pd.isna(macd) else None,
                "signal_line": round(float(macd_signal), 4) if not pd.isna(macd_signal) else None,
                "trend": macd_trend
            },
            "bollinger_bands": {
                "upper": round(float(bb_upper), 2) if not pd.isna(bb_upper) else None,
                "middle": round(float(bb_middle), 2) if not pd.isna(bb_middle) else None,
                "lower": round(float(bb_lower), 2) if not pd.isna(bb_lower) else None,
                "position": bb_position
            },
            "moving_averages": {
                "sma_20": round(float(sma_20), 2) if not pd.isna(sma_20) else None,
                "sma_50": round(float(sma_50), 2) if not pd.isna(sma_50) else None,
                "sma_200": round(float(sma_200), 2) if not pd.isna(sma_200) else None,
                "signals": ma_signals
            },
            "current_price": round(float(close), 2) if not pd.isna(close) else None
        }
    
    @staticmethod
    def get_trading_recommendation(df: pd.DataFrame) -> Dict[str, Any]:
        """기술적 지표 기반 매매 추천"""
        signals = TechnicalIndicators.get_signal_summary(df)
        
        if "error" in signals:
            return {"recommendation": "N/A", "reason": signals["error"]}
        
        score = 0
        reasons = []
        
        # RSI 점수
        rsi_signal = signals["rsi"]["signal"]
        if rsi_signal == "과매도":
            score += 2
            reasons.append("RSI 과매도 구간 (매수 기회)")
        elif rsi_signal == "과매수":
            score -= 2
            reasons.append("RSI 과매수 구간 (매도 고려)")
        
        # MACD 점수
        macd_trend = signals["macd"]["trend"]
        if macd_trend == "상승":
            score += 1
            reasons.append("MACD 상승 추세")
        elif macd_trend == "하락":
            score -= 1
            reasons.append("MACD 하락 추세")
        
        # 볼린저 밴드 점수
        bb_position = signals["bollinger_bands"]["position"]
        if bb_position == "하단 이탈":
            score += 1
            reasons.append("볼린저 밴드 하단 이탈 (반등 가능)")
        elif bb_position == "상단 이탈":
            score -= 1
            reasons.append("볼린저 밴드 상단 이탈 (조정 가능)")
        
        # 이동평균 점수
        ma_signals = signals["moving_averages"]["signals"]
        if "골든크로스 유지" in ma_signals:
            score += 1
            reasons.append("장기 상승 추세 (골든크로스)")
        if "데드크로스 유지" in ma_signals:
            score -= 1
            reasons.append("장기 하락 추세 (데드크로스)")
        
        # 최종 추천
        if score >= 2:
            recommendation = "매수"
            confidence = min(90, 60 + score * 10)
        elif score <= -2:
            recommendation = "매도"
            confidence = min(90, 60 + abs(score) * 10)
        else:
            recommendation = "보유"
            confidence = 50 + abs(score) * 5
        
        return {
            "recommendation": recommendation,
            "confidence": confidence,
            "score": score,
            "reasons": reasons,
            "indicators": signals
        }


# 싱글톤 인스턴스
technical_indicators = TechnicalIndicators()
