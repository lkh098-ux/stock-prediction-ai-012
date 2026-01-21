import React from 'react';
import { Star, TrendingUp, TrendingDown, Minus, Trash2, RefreshCw } from 'lucide-react';

/**
 * 관심 종목 패널
 */
const WatchlistPanel = ({
    watchlist,
    loading,
    onSelect,
    onRemove,
    onRefresh,
    onAdd
}) => {
    const getChangeColor = (change) => {
        if (change > 0) return 'text-terminal-success';
        if (change < 0) return 'text-terminal-danger';
        return 'text-terminal-muted';
    };

    const getChangeIcon = (change) => {
        if (change > 0) return <TrendingUp className="w-3 h-3" />;
        if (change < 0) return <TrendingDown className="w-3 h-3" />;
        return <Minus className="w-3 h-3" />;
    };

    const getRecBadge = (rec) => {
        const styles = {
            '매수': 'bg-terminal-success/20 text-terminal-success border-terminal-success',
            '매도': 'bg-terminal-danger/20 text-terminal-danger border-terminal-danger',
            '보유': 'bg-terminal-warning/20 text-terminal-warning border-terminal-warning'
        };
        return styles[rec] || 'bg-terminal-muted/20 text-terminal-muted';
    };

    return (
        <div className="terminal-card">
            {/* 헤더 */}
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                    <Star className="w-5 h-5 text-terminal-warning" />
                    <span className="text-terminal-accent text-sm uppercase tracking-wider font-semibold">
                        WATCHLIST
                    </span>
                    <span className="text-terminal-muted text-xs">
                        ({watchlist?.length || 0})
                    </span>
                </div>
                <div className="flex gap-2">
                    <button
                        onClick={onRefresh}
                        disabled={loading}
                        className="p-1 hover:bg-terminal-bg rounded transition-colors"
                        title="새로고침"
                    >
                        <RefreshCw className={`w-4 h-4 text-terminal-muted hover:text-terminal-accent ${loading ? 'animate-spin' : ''}`} />
                    </button>
                </div>
            </div>

            {/* 테이블 */}
            {loading ? (
                <div className="flex items-center justify-center py-8">
                    <div className="loading-spinner w-6 h-6"></div>
                </div>
            ) : watchlist && watchlist.length > 0 ? (
                <div className="overflow-x-auto">
                    <table className="terminal-table text-sm">
                        <thead>
                            <tr>
                                <th>종목</th>
                                <th className="text-right">현재가</th>
                                <th className="text-right">등락률</th>
                                <th className="text-center">AI 추천</th>
                                <th className="text-center">신뢰도</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody>
                            {watchlist.map((item) => (
                                <tr
                                    key={item.ticker}
                                    className="cursor-pointer hover:bg-terminal-bg transition-colors"
                                    onClick={() => onSelect(item.ticker)}
                                >
                                    <td>
                                        <div className="flex items-center gap-2">
                                            <Star className="w-3 h-3 text-terminal-warning" />
                                            <div>
                                                <div className="font-semibold text-terminal-text">
                                                    {item.ticker}
                                                </div>
                                                <div className="text-terminal-muted text-xs truncate max-w-[100px]">
                                                    {item.name}
                                                </div>
                                            </div>
                                        </div>
                                    </td>
                                    <td className="text-right font-mono">
                                        {item.current_price ? `$${item.current_price}` : '-'}
                                    </td>
                                    <td className={`text-right font-mono ${getChangeColor(item.change_percent)}`}>
                                        <div className="flex items-center justify-end gap-1">
                                            {getChangeIcon(item.change_percent)}
                                            {item.change_percent != null
                                                ? `${item.change_percent > 0 ? '+' : ''}${item.change_percent.toFixed(2)}%`
                                                : '-'
                                            }
                                        </div>
                                    </td>
                                    <td className="text-center">
                                        {item.recommendation ? (
                                            <span className={`px-2 py-0.5 rounded border text-xs font-medium ${getRecBadge(item.recommendation)}`}>
                                                {item.recommendation}
                                            </span>
                                        ) : '-'}
                                    </td>
                                    <td className="text-center text-terminal-muted">
                                        {item.confidence ? `${item.confidence}%` : '-'}
                                    </td>
                                    <td>
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                onRemove(item.ticker);
                                            }}
                                            className="p-1 hover:bg-terminal-danger/20 rounded transition-colors"
                                            title="삭제"
                                        >
                                            <Trash2 className="w-4 h-4 text-terminal-muted hover:text-terminal-danger" />
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            ) : (
                <div className="text-center py-8">
                    <Star className="w-8 h-8 text-terminal-muted mx-auto mb-2 opacity-50" />
                    <p className="text-terminal-muted text-sm">
                        관심 종목이 없습니다
                    </p>
                    <p className="text-terminal-muted text-xs mt-1">
                        종목을 검색하여 추가하세요
                    </p>
                </div>
            )}
        </div>
    );
};

export default WatchlistPanel;
