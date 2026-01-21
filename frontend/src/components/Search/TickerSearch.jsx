import React, { useState } from 'react';
import { Search, TrendingUp, TrendingDown, Star, BarChart2 } from 'lucide-react';

/**
 * 종목 검색 컴포넌트
 */
const TickerSearch = ({ onSearch, onAnalyze, loading }) => {
    const [query, setQuery] = useState('');
    const [analysisType, setAnalysisType] = useState('stock'); // stock, index

    const popularTickers = [
        { ticker: 'AAPL', name: 'Apple', type: 'stock' },
        { ticker: 'MSFT', name: 'Microsoft', type: 'stock' },
        { ticker: 'GOOGL', name: 'Alphabet', type: 'stock' },
        { ticker: 'NVDA', name: 'NVIDIA', type: 'stock' },
        { ticker: 'TSLA', name: 'Tesla', type: 'stock' },
        { ticker: '^GSPC', name: 'S&P 500', type: 'index' },
        { ticker: '^IXIC', name: 'NASDAQ', type: 'index' },
        { ticker: '^DJI', name: 'Dow Jones', type: 'index' },
    ];

    const handleSubmit = (e) => {
        e.preventDefault();
        if (query.trim()) {
            onSearch(query.trim().toUpperCase());
        }
    };

    const handleQuickSelect = (ticker) => {
        setQuery(ticker);
        onSearch(ticker);
    };

    return (
        <div className="terminal-card">
            {/* 분석 유형 토글 */}
            <div className="flex items-center gap-2 mb-4">
                <button
                    onClick={() => setAnalysisType('stock')}
                    className={`px-4 py-2 rounded text-sm font-medium transition-all ${analysisType === 'stock'
                            ? 'bg-terminal-accent text-terminal-bg'
                            : 'bg-terminal-bg text-terminal-muted hover:text-terminal-text'
                        }`}
                >
                    <TrendingUp className="w-4 h-4 inline mr-1" />
                    개별 종목 분석
                </button>
                <button
                    onClick={() => setAnalysisType('index')}
                    className={`px-4 py-2 rounded text-sm font-medium transition-all ${analysisType === 'index'
                            ? 'bg-terminal-accent text-terminal-bg'
                            : 'bg-terminal-bg text-terminal-muted hover:text-terminal-text'
                        }`}
                >
                    <BarChart2 className="w-4 h-4 inline mr-1" />
                    시장 지수 분석
                </button>
            </div>

            {/* 검색 폼 */}
            <form onSubmit={handleSubmit} className="flex gap-2 mb-4">
                <div className="relative flex-1">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-terminal-muted" />
                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value.toUpperCase())}
                        placeholder={analysisType === 'stock' ? "티커 입력 (예: AAPL, TSLA)" : "지수 입력 (예: ^GSPC, ^IXIC)"}
                        className="terminal-input pl-10"
                        disabled={loading}
                    />
                </div>
                <button
                    type="submit"
                    disabled={loading || !query.trim()}
                    className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    {loading ? (
                        <div className="loading-spinner w-5 h-5"></div>
                    ) : (
                        '검색'
                    )}
                </button>
                <button
                    type="button"
                    onClick={() => onAnalyze(query.trim().toUpperCase())}
                    disabled={loading || !query.trim()}
                    className="btn-success disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    🤖 AI 분석
                </button>
            </form>

            {/* 인기 종목/지수 */}
            <div>
                <span className="text-terminal-muted text-xs uppercase tracking-wider">
                    {analysisType === 'stock' ? '인기 종목' : '주요 지수'}
                </span>
                <div className="flex flex-wrap gap-2 mt-2">
                    {popularTickers
                        .filter(t => t.type === analysisType)
                        .map(({ ticker, name }) => (
                            <button
                                key={ticker}
                                onClick={() => handleQuickSelect(ticker)}
                                className="px-3 py-1 bg-terminal-bg border border-terminal-border rounded text-sm hover:border-terminal-accent hover:text-terminal-accent transition-all"
                            >
                                <span className="font-semibold">{ticker}</span>
                                <span className="text-terminal-muted ml-1 text-xs">{name}</span>
                            </button>
                        ))
                    }
                </div>
            </div>
        </div>
    );
};

export default TickerSearch;
