import React, { useState, useEffect } from 'react';
import { Settings, Star, RefreshCw } from 'lucide-react';

// Components
import MacroTicker from './components/Dashboard/MacroTicker';
import StockChart from './components/Dashboard/StockChart';
import TechnicalPanel from './components/Dashboard/TechnicalPanel';
import InsightCard from './components/Dashboard/InsightCard';
import TickerSearch from './components/Search/TickerSearch';
import WatchlistPanel from './components/Watchlist/WatchlistPanel';
import SettingsModal from './components/Settings/SettingsModal';

// API
import { stocksApi, predictionsApi, watchlistApi } from './services/api';

function App() {
    // State
    const [currentTicker, setCurrentTicker] = useState(null);
    const [stockData, setStockData] = useState(null);
    const [stockInfo, setStockInfo] = useState(null);
    const [predictions, setPredictions] = useState(null);
    const [technical, setTechnical] = useState(null);
    const [macroData, setMacroData] = useState(null);
    const [sahmRule, setSahmRule] = useState(null);
    const [watchlist, setWatchlist] = useState([]);

    // Loading states
    const [loadingChart, setLoadingChart] = useState(false);
    const [loadingPrediction, setLoadingPrediction] = useState(false);
    const [loadingMacro, setLoadingMacro] = useState(false);
    const [loadingWatchlist, setLoadingWatchlist] = useState(false);

    // UI state
    const [settingsOpen, setSettingsOpen] = useState(false);
    const [error, setError] = useState(null);

    // 초기 로드
    useEffect(() => {
        loadMacroData();
        loadWatchlist();
    }, []);

    // 거시경제 지표 로드
    const loadMacroData = async () => {
        setLoadingMacro(true);
        try {
            const [macroRes, sahmRes] = await Promise.all([
                predictionsApi.getMacro().catch(() => null),
                predictionsApi.getSahmRule().catch(() => null)
            ]);

            if (macroRes) setMacroData(macroRes.data);
            if (sahmRes) setSahmRule(sahmRes.data);
        } catch (err) {
            console.error('거시경제 지표 로드 실패:', err);
        }
        setLoadingMacro(false);
    };

    // 관심 종목 로드
    const loadWatchlist = async () => {
        setLoadingWatchlist(true);
        try {
            const res = await watchlistApi.getWithAnalysis();
            setWatchlist(res.data);
        } catch (err) {
            console.error('관심 종목 로드 실패:', err);
        }
        setLoadingWatchlist(false);
    };

    // 종목 검색
    const handleSearch = async (ticker) => {
        setError(null);
        setLoadingChart(true);
        setCurrentTicker(ticker);
        setPredictions(null);

        try {
            // 주가 데이터 및 정보 로드
            const [dataRes, infoRes, techRes] = await Promise.all([
                stocksApi.getData(ticker, '1y'),
                stocksApi.getInfo(ticker),
                stocksApi.getTechnical(ticker)
            ]);

            setStockData(dataRes.data.data);
            setStockInfo(infoRes.data);
            setTechnical(techRes.data);
        } catch (err) {
            setError(`'${ticker}' 데이터를 불러올 수 없습니다.`);
            setStockData(null);
            setStockInfo(null);
        }
        setLoadingChart(false);
    };

    // AI 분석
    const handleAnalyze = async (ticker) => {
        if (!ticker) return;

        setError(null);
        setLoadingPrediction(true);
        setCurrentTicker(ticker);

        try {
            // 먼저 데이터 로드
            if (!stockData || stockInfo?.ticker !== ticker) {
                await handleSearch(ticker);
            }

            // AI 분석 수행
            const res = await predictionsApi.analyze(ticker, 5);
            setPredictions(res.data);
        } catch (err) {
            const errMsg = err.response?.data?.detail || 'AI 분석에 실패했습니다.';
            setError(errMsg);
        }
        setLoadingPrediction(false);
    };

    // 관심 종목 추가
    const handleAddToWatchlist = async (ticker) => {
        try {
            await watchlistApi.add({ ticker });
            loadWatchlist();
        } catch (err) {
            if (err.response?.status === 400) {
                setError('이미 등록된 종목입니다.');
            }
        }
    };

    // 관심 종목 삭제
    const handleRemoveFromWatchlist = async (ticker) => {
        try {
            await watchlistApi.remove(ticker);
            loadWatchlist();
        } catch (err) {
            console.error('삭제 실패:', err);
        }
    };

    return (
        <div className="min-h-screen bg-terminal-bg">
            {/* 상단 거시경제 티커 */}
            <MacroTicker
                macroData={macroData}
                sahmRule={sahmRule}
                loading={loadingMacro}
            />

            {/* 헤더 */}
            <header className="bg-terminal-surface border-b border-terminal-border">
                <div className="container mx-auto px-4 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <h1 className="text-xl font-bold text-terminal-accent">
                                📊 Quant Predictor
                            </h1>
                            <span className="text-terminal-muted text-sm">
                                AI 주가 예측 시스템
                            </span>
                        </div>
                        <div className="flex items-center gap-3">
                            {currentTicker && (
                                <button
                                    onClick={() => handleAddToWatchlist(currentTicker)}
                                    className="flex items-center gap-1 px-3 py-1 bg-terminal-bg hover:bg-terminal-warning/20 rounded text-sm transition-colors"
                                    title="관심 종목 추가"
                                >
                                    <Star className="w-4 h-4 text-terminal-warning" />
                                    추가
                                </button>
                            )}
                            <button
                                onClick={() => setSettingsOpen(true)}
                                className="p-2 hover:bg-terminal-bg rounded transition-colors"
                                title="설정"
                            >
                                <Settings className="w-5 h-5 text-terminal-muted hover:text-terminal-accent" />
                            </button>
                        </div>
                    </div>
                </div>
            </header>

            {/* 메인 콘텐츠 */}
            <main className="container mx-auto px-4 py-6">
                {/* 에러 메시지 */}
                {error && (
                    <div className="mb-4 p-3 bg-terminal-danger/20 border border-terminal-danger/50 rounded text-terminal-danger text-sm">
                        {error}
                    </div>
                )}

                {/* 검색 */}
                <div className="mb-6">
                    <TickerSearch
                        onSearch={handleSearch}
                        onAnalyze={handleAnalyze}
                        loading={loadingChart || loadingPrediction}
                    />
                </div>

                {/* 현재 종목 정보 */}
                {stockInfo && (
                    <div className="mb-4 flex items-center gap-4">
                        <h2 className="text-2xl font-bold">
                            {stockInfo.ticker}
                            <span className="text-terminal-muted text-lg ml-2">{stockInfo.name}</span>
                        </h2>
                        <span className="text-3xl font-bold text-terminal-accent">
                            ${stockInfo.current_price?.toFixed(2)}
                        </span>
                    </div>
                )}

                {/* 메인 그리드 */}
                <div className="grid grid-cols-12 gap-6">
                    {/* 차트 영역 */}
                    <div className="col-span-12 lg:col-span-8">
                        <StockChart
                            stockData={stockData}
                            predictions={predictions}
                            ticker={currentTicker}
                            loading={loadingChart}
                        />

                        {/* 기술적 지표 */}
                        <div className="mt-4">
                            <TechnicalPanel
                                stockData={stockData}
                                loading={loadingChart}
                            />
                        </div>
                    </div>

                    {/* AI 인사이트 */}
                    <div className="col-span-12 lg:col-span-4">
                        <InsightCard
                            prediction={predictions}
                            technical={technical}
                            loading={loadingPrediction}
                            onAnalyze={() => handleAnalyze(currentTicker)}
                        />
                    </div>
                </div>

                {/* 관심 종목 */}
                <div className="mt-6">
                    <WatchlistPanel
                        watchlist={watchlist}
                        loading={loadingWatchlist}
                        onSelect={handleSearch}
                        onRemove={handleRemoveFromWatchlist}
                        onRefresh={loadWatchlist}
                    />
                </div>
            </main>

            {/* 설정 모달 */}
            <SettingsModal
                isOpen={settingsOpen}
                onClose={() => setSettingsOpen(false)}
            />
        </div>
    );
}

export default App;
