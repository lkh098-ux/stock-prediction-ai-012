import React, { useMemo } from 'react';
import Plot from 'react-plotly.js';

/**
 * 인터랙티브 주가 차트 (Plotly)
 */
const StockChart = ({ stockData, predictions, ticker, loading }) => {
    const chartData = useMemo(() => {
        if (!stockData || stockData.length === 0) return null;

        // 날짜 및 가격 추출
        const dates = stockData.map(d => d.date);
        const closes = stockData.map(d => d.close);
        const opens = stockData.map(d => d.open);
        const highs = stockData.map(d => d.high);
        const lows = stockData.map(d => d.low);
        const volumes = stockData.map(d => d.volume);

        // 이동평균선
        const sma20 = stockData.map(d => d.sma_20);
        const sma50 = stockData.map(d => d.sma_50);

        // 볼린저 밴드
        const bbUpper = stockData.map(d => d.bb_upper);
        const bbLower = stockData.map(d => d.bb_lower);

        const traces = [
            // 캔들스틱 차트
            {
                type: 'candlestick',
                x: dates,
                open: opens,
                high: highs,
                low: lows,
                close: closes,
                name: ticker,
                increasing: { line: { color: '#00ff88' } },
                decreasing: { line: { color: '#ff4757' } },
                xaxis: 'x',
                yaxis: 'y'
            },
            // 20일 이동평균
            {
                type: 'scatter',
                mode: 'lines',
                x: dates,
                y: sma20,
                name: 'SMA 20',
                line: { color: '#ffa502', width: 1 },
                xaxis: 'x',
                yaxis: 'y'
            },
            // 50일 이동평균
            {
                type: 'scatter',
                mode: 'lines',
                x: dates,
                y: sma50,
                name: 'SMA 50',
                line: { color: '#00d4ff', width: 1 },
                xaxis: 'x',
                yaxis: 'y'
            },
            // 볼린저 밴드 상단
            {
                type: 'scatter',
                mode: 'lines',
                x: dates,
                y: bbUpper,
                name: 'BB Upper',
                line: { color: 'rgba(127, 140, 141, 0.5)', width: 1, dash: 'dot' },
                showlegend: false,
                xaxis: 'x',
                yaxis: 'y'
            },
            // 볼린저 밴드 하단
            {
                type: 'scatter',
                mode: 'lines',
                x: dates,
                y: bbLower,
                name: 'BB Lower',
                line: { color: 'rgba(127, 140, 141, 0.5)', width: 1, dash: 'dot' },
                fill: 'tonexty',
                fillcolor: 'rgba(127, 140, 141, 0.1)',
                showlegend: false,
                xaxis: 'x',
                yaxis: 'y'
            },
            // 거래량
            {
                type: 'bar',
                x: dates,
                y: volumes,
                name: 'Volume',
                marker: { color: 'rgba(0, 212, 255, 0.3)' },
                xaxis: 'x',
                yaxis: 'y2'
            }
        ];

        // 예측 라인 추가
        if (predictions && predictions.predicted_prices) {
            const lastDate = new Date(dates[dates.length - 1]);
            const predDates = predictions.predicted_prices.map((_, i) => {
                const d = new Date(lastDate);
                d.setDate(d.getDate() + i + 1);
                return d.toISOString().split('T')[0];
            });

            traces.push({
                type: 'scatter',
                mode: 'lines+markers',
                x: [dates[dates.length - 1], ...predDates],
                y: [closes[closes.length - 1], ...predictions.predicted_prices],
                name: 'AI 예측',
                line: { color: '#00ff88', width: 2, dash: 'dash' },
                marker: { size: 8 },
                xaxis: 'x',
                yaxis: 'y'
            });
        }

        return traces;
    }, [stockData, predictions, ticker]);

    const layout = {
        autosize: true,
        height: 500,
        margin: { l: 50, r: 50, t: 30, b: 50 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        font: { color: '#e1e1e1', family: 'JetBrains Mono' },
        xaxis: {
            type: 'date',
            rangeslider: { visible: false },
            gridcolor: 'rgba(15, 52, 96, 0.5)',
            linecolor: '#0f3460',
            tickfont: { size: 10 }
        },
        yaxis: {
            title: '가격',
            side: 'left',
            gridcolor: 'rgba(15, 52, 96, 0.5)',
            linecolor: '#0f3460',
            tickfont: { size: 10 },
            domain: [0.2, 1]
        },
        yaxis2: {
            title: '거래량',
            side: 'right',
            overlaying: 'y',
            gridcolor: 'transparent',
            tickfont: { size: 10 },
            domain: [0, 0.18]
        },
        legend: {
            x: 0,
            y: 1.1,
            orientation: 'h',
            font: { size: 10 }
        },
        dragmode: 'zoom',
        hovermode: 'x unified'
    };

    if (loading) {
        return (
            <div className="chart-container h-[500px] flex items-center justify-center">
                <div className="text-center">
                    <div className="loading-spinner w-8 h-8 mx-auto mb-2"></div>
                    <span className="text-terminal-muted">차트 로딩 중...</span>
                </div>
            </div>
        );
    }

    if (!chartData) {
        return (
            <div className="chart-container h-[500px] flex items-center justify-center">
                <span className="text-terminal-muted">종목을 검색하여 차트를 확인하세요</span>
            </div>
        );
    }

    return (
        <div className="chart-container">
            <Plot
                data={chartData}
                layout={layout}
                config={{
                    responsive: true,
                    displayModeBar: true,
                    modeBarButtonsToRemove: ['lasso2d', 'select2d'],
                    displaylogo: false
                }}
                style={{ width: '100%', height: '500px' }}
            />
        </div>
    );
};

export default StockChart;
