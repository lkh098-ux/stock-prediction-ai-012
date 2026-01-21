import React from 'react';
import { TrendingUp, TrendingDown, Activity, AlertTriangle } from 'lucide-react';

/**
 * 상단 거시경제 지표 전광판
 */
const MacroTicker = ({ macroData, sahmRule, loading }) => {
    const indicators = [
        {
            label: '실업률',
            key: 'unemployment_rate',
            suffix: '%',
            icon: Activity,
            format: (v) => v?.toFixed(1) || 'N/A'
        },
        {
            label: 'CPI',
            key: 'cpi',
            suffix: '',
            icon: TrendingUp,
            format: (v) => v?.toFixed(1) || 'N/A'
        },
        {
            label: 'Fed 금리',
            key: 'fed_funds_rate',
            suffix: '%',
            icon: TrendingDown,
            format: (v) => v?.toFixed(2) || 'N/A'
        },
        {
            label: '10Y 국채',
            key: 'treasury_10y',
            suffix: '%',
            icon: Activity,
            format: (v) => v?.toFixed(2) || 'N/A'
        }
    ];

    if (loading) {
        return (
            <div className="bg-terminal-surface border-b border-terminal-border py-3">
                <div className="container mx-auto px-4">
                    <div className="flex items-center justify-center gap-2">
                        <div className="loading-spinner w-4 h-4"></div>
                        <span className="text-terminal-muted text-sm">거시경제 지표 로딩 중...</span>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="bg-terminal-surface border-b border-terminal-border">
            <div className="container mx-auto px-4">
                <div className="flex items-center justify-between py-3">
                    {/* 거시경제 지표 */}
                    <div className="flex items-center gap-6">
                        <span className="text-terminal-accent text-xs uppercase tracking-wider font-semibold">
                            📊 MACRO
                        </span>

                        {indicators.map((ind) => {
                            const value = macroData?.[ind.key];
                            const Icon = ind.icon;

                            return (
                                <div key={ind.key} className="flex items-center gap-2">
                                    <Icon className="w-4 h-4 text-terminal-muted" />
                                    <span className="text-terminal-muted text-sm">{ind.label}</span>
                                    <span className="text-terminal-text font-semibold">
                                        {ind.format(value)}{ind.suffix}
                                    </span>
                                </div>
                            );
                        })}
                    </div>

                    {/* 사함의 법칙 경고 */}
                    {sahmRule?.triggered && (
                        <div className="flex items-center gap-2 text-terminal-danger animate-pulse">
                            <AlertTriangle className="w-4 h-4" />
                            <span className="text-sm font-semibold">⚠️ 경기침체 신호 감지</span>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default MacroTicker;
