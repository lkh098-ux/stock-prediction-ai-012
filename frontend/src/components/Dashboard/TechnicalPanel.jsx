import React, { useMemo } from 'react';
import Plot from 'react-plotly.js';

/**
 * 기술적 지표 패널 (RSI, MACD)
 */
const TechnicalPanel = ({ stockData, loading }) => {
    const chartData = useMemo(() => {
        if (!stockData || stockData.length === 0) return null;

        const dates = stockData.map(d => d.date);
        const rsi = stockData.map(d => d.rsi);
        const macd = stockData.map(d => d.macd);
        const macdSignal = stockData.map(d => d.macd_signal);
        const macdHistogram = stockData.map(d => d.macd_histogram);

        return { dates, rsi, macd, macdSignal, macdHistogram };
    }, [stockData]);

    if (loading || !chartData) {
        return (
            <div className="terminal-card h-[200px] flex items-center justify-center">
                <span className="text-terminal-muted text-sm">
                    {loading ? '로딩 중...' : '데이터 없음'}
                </span>
            </div>
        );
    }

    // RSI 차트
    const rsiTraces = [
        {
            type: 'scatter',
            mode: 'lines',
            x: chartData.dates,
            y: chartData.rsi,
            name: 'RSI',
            line: { color: '#00d4ff', width: 1.5 }
        },
        // 과매수/과매도 라인
        {
            type: 'scatter',
            mode: 'lines',
            x: chartData.dates,
            y: Array(chartData.dates.length).fill(70),
            name: '과매수 (70)',
            line: { color: '#ff4757', width: 1, dash: 'dash' },
            showlegend: false
        },
        {
            type: 'scatter',
            mode: 'lines',
            x: chartData.dates,
            y: Array(chartData.dates.length).fill(30),
            name: '과매도 (30)',
            line: { color: '#00ff88', width: 1, dash: 'dash' },
            showlegend: false
        }
    ];

    // MACD 차트
    const macdTraces = [
        {
            type: 'scatter',
            mode: 'lines',
            x: chartData.dates,
            y: chartData.macd,
            name: 'MACD',
            line: { color: '#00d4ff', width: 1.5 }
        },
        {
            type: 'scatter',
            mode: 'lines',
            x: chartData.dates,
            y: chartData.macdSignal,
            name: 'Signal',
            line: { color: '#ffa502', width: 1.5 }
        },
        {
            type: 'bar',
            x: chartData.dates,
            y: chartData.macdHistogram,
            name: 'Histogram',
            marker: {
                color: chartData.macdHistogram.map(v => v >= 0 ? '#00ff88' : '#ff4757')
            }
        }
    ];

    const commonLayout = {
        autosize: true,
        height: 150,
        margin: { l: 40, r: 20, t: 30, b: 30 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        font: { color: '#e1e1e1', family: 'JetBrains Mono', size: 10 },
        xaxis: {
            type: 'date',
            showgrid: false,
            linecolor: '#0f3460',
            tickfont: { size: 8 }
        },
        yaxis: {
            gridcolor: 'rgba(15, 52, 96, 0.3)',
            linecolor: '#0f3460',
            tickfont: { size: 8 }
        },
        legend: {
            x: 0,
            y: 1.2,
            orientation: 'h',
            font: { size: 9 }
        },
        hovermode: 'x unified'
    };

    return (
        <div className="grid grid-cols-2 gap-4">
            {/* RSI */}
            <div className="terminal-card">
                <div className="text-terminal-accent text-xs uppercase tracking-wider mb-2">
                    📈 RSI (상대강도지수)
                </div>
                <Plot
                    data={rsiTraces}
                    layout={{
                        ...commonLayout,
                        title: null,
                        yaxis: { ...commonLayout.yaxis, range: [0, 100] }
                    }}
                    config={{ responsive: true, displayModeBar: false }}
                    style={{ width: '100%', height: '150px' }}
                />
            </div>

            {/* MACD */}
            <div className="terminal-card">
                <div className="text-terminal-accent text-xs uppercase tracking-wider mb-2">
                    📊 MACD
                </div>
                <Plot
                    data={macdTraces}
                    layout={commonLayout}
                    config={{ responsive: true, displayModeBar: false }}
                    style={{ width: '100%', height: '150px' }}
                />
            </div>
        </div>
    );
};

export default TechnicalPanel;
