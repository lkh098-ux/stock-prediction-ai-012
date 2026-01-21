import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// ============== 주식 API ==============

export const stocksApi = {
    // 종목 정보 조회
    getInfo: (ticker) => api.get(`/stocks/${ticker}/info`),

    // 주가 데이터 조회 (기술적 지표 포함)
    getData: (ticker, period = '1y') =>
        api.get(`/stocks/${ticker}/data`, { params: { period } }),

    // 기술적 지표 요약
    getTechnical: (ticker) => api.get(`/stocks/${ticker}/technical`),

    // 매매 추천
    getRecommendation: (ticker) => api.get(`/stocks/${ticker}/recommendation`),

    // 종목 검색
    search: (query) => api.get('/stocks/search', { params: { q: query } }),
};

// ============== 예측 API ==============

export const predictionsApi = {
    // 모델 학습
    train: (ticker, retrain = false) =>
        api.post('/predictions/train', { ticker, retrain }),

    // 예측 수행
    predict: (ticker, horizon = 5) =>
        api.post('/predictions/predict', { ticker, horizon }),

    // 종합 분석 (학습 + 예측)
    analyze: (ticker, horizon = 5) =>
        api.post(`/predictions/analyze/${ticker}`, null, { params: { horizon } }),

    // 거시경제 지표
    getMacro: () => api.get('/predictions/macro'),

    // 사함의 법칙
    getSahmRule: () => api.get('/predictions/sahm-rule'),
};

// ============== 관심종목 API ==============

export const watchlistApi = {
    // 목록 조회
    getAll: () => api.get('/watchlist/'),

    // 분석 포함 목록
    getWithAnalysis: () => api.get('/watchlist/with-analysis'),

    // 추가
    add: (item) => api.post('/watchlist/', item),

    // 삭제
    remove: (ticker) => api.delete(`/watchlist/${ticker}`),

    // 수정
    update: (ticker, data) => api.put(`/watchlist/${ticker}`, data),
};

// ============== 설정 API ==============

export const settingsApi = {
    // 설정 조회
    get: () => api.get('/settings/'),

    // 설정 업데이트
    update: (settings) => api.put('/settings/', settings),

    // 즉시 분석 실행
    runAnalysis: () => api.post('/settings/run-analysis'),

    // 스케줄러 상태
    getSchedulerStatus: () => api.get('/settings/scheduler-status'),
};

export default api;
