import React from 'react';
import { TrendingUp, TrendingDown, Minus, Sparkles, Target, BarChart3 } from 'lucide-react';

/**
 * AI 인사이트 카드
 */
const InsightCard = ({ prediction, technical, loading, onAnalyze }) => {
    if (loading) {
        return (
            <div className="terminal-card h-full flex items-center justify-center">
                <div className="text-center">
                    <div className="loading-spinner w-8 h-8 mx-auto mb-2"></div>
                    <span className="text-terminal-muted text-sm">AI 분석 중...</span>
                </div>
            </div>
        );
    }

    if (!prediction) {
        return (
            <div className="terminal-card h-full flex flex-col items-center justify-center text-center p-6">
                <Sparkles className="w-12 h-12 text-terminal-accent mb-4 opacity-50" />
                <h3 className="text-lg font-semibold mb-2">AI 분석 대기</h3>
                <p className="text-terminal-muted text-sm mb-4">
                    종목을 검색하고 분석을 시작하세요
                </p>
                {onAnalyze && (
                    <button
                        onClick={onAnalyze}
                        className="btn-primary text-sm"
                    >
                        분석 시작
                    </button>
                )}
            </div>
        );
    }

    const {
        ticker,
        current_price,
        predicted_final,
        change_percent,
        direction,
        recommendation,
        confidence,
        horizon_days
    } = prediction;

    // 방향에 따른 스타일
    const directionStyles = {
        '상승': { color: 'text-terminal-success', icon: TrendingUp, bg: 'bg-terminal-success/10' },
        '하락': { color: 'text-terminal-danger', icon: TrendingDown, bg: 'bg-terminal-danger/10' },
        '보합': { color: 'text-terminal-warning', icon: Minus, bg: 'bg-terminal-warning/10' }
    };

    const style = directionStyles[direction] || directionStyles['보합'];
    const DirectionIcon = style.icon;

    // 추천에 따른 배지 색상
    const recColors = {
        '매수': 'bg-terminal-success text-terminal-bg',
        '매도': 'bg-terminal-danger text-white',
        '보유': 'bg-terminal-warning text-terminal-bg'
    };

    return (
        <div className="terminal-card h-full flex flex-col">
            {/* 헤더 */}
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                    <Sparkles className="w-5 h-5 text-terminal-accent" />
                    <span className="text-terminal-accent text-sm uppercase tracking-wider font-semibold">
                        AI INSIGHT
                    </span>
                </div>
                <span className={`px-2 py-1 rounded text-xs font-bold ${recColors[recommendation]}`}>
                    {recommendation}
                </span>
            </div>

            {/* 메인 예측 */}
            <div className={`${style.bg} rounded-lg p-4 mb-4`}>
                <div className="flex items-center gap-2 mb-2">
                    <DirectionIcon className={`w-6 h-6 ${style.color}`} />
                    <span className={`text-2xl font-bold ${style.color}`}>
                        {direction}
                    </span>
                </div>
                <p className="text-terminal-text">
                    AI는 향후 <span className="font-bold text-terminal-accent">{horizon_days}일</span> 내{' '}
                    <span className={`font-bold ${style.color}`}>
                        {change_percent > 0 ? '+' : ''}{change_percent}%
                    </span> 변동을 예측합니다.
                </p>
            </div>

            {/* 가격 정보 */}
            <div className="grid grid-cols-2 gap-3 mb-4">
                <div className="bg-terminal-bg rounded p-3">
                    <div className="text-terminal-muted text-xs mb-1">현재가</div>
                    <div className="text-lg font-bold">${current_price}</div>
                </div>
                <div className="bg-terminal-bg rounded p-3">
                    <div className="text-terminal-muted text-xs mb-1">예측가</div>
                    <div className={`text-lg font-bold ${style.color}`}>${predicted_final}</div>
                </div>
            </div>

            {/* 신뢰도 */}
            <div className="mb-4">
                <div className="flex items-center justify-between mb-1">
                    <span className="text-terminal-muted text-sm">예측 신뢰도</span>
                    <span className="text-terminal-accent font-bold">{confidence}%</span>
                </div>
                <div className="h-2 bg-terminal-bg rounded-full overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-terminal-accent to-terminal-success transition-all duration-500"
                        style={{ width: `${confidence}%` }}
                    ></div>
                </div>
            </div>

            {/* 기술적 지표 요약 */}
            {technical && (
                <div className="mt-auto">
                    <div className="text-terminal-muted text-xs mb-2 uppercase tracking-wider">
                        기술적 신호
                    </div>
                    <div className="grid grid-cols-3 gap-2 text-xs">
                        <div className="bg-terminal-bg rounded p-2 text-center">
                            <div className="text-terminal-muted">RSI</div>
                            <div className="font-semibold">
                                {technical.rsi?.value || 'N/A'}
                            </div>
                            <div className={`text-xs ${technical.rsi?.signal === '과매수' ? 'text-terminal-danger' :
                                    technical.rsi?.signal === '과매도' ? 'text-terminal-success' :
                                        'text-terminal-muted'
                                }`}>
                                {technical.rsi?.signal || ''}
                            </div>
                        </div>
                        <div className="bg-terminal-bg rounded p-2 text-center">
                            <div className="text-terminal-muted">MACD</div>
                            <div className={`font-semibold ${technical.macd?.trend === '상승' ? 'text-terminal-success' : 'text-terminal-danger'
                                }`}>
                                {technical.macd?.trend || 'N/A'}
                            </div>
                        </div>
                        <div className="bg-terminal-bg rounded p-2 text-center">
                            <div className="text-terminal-muted">BB</div>
                            <div className="font-semibold truncate text-xs">
                                {technical.bollinger_bands?.position || 'N/A'}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default InsightCard;
