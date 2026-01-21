import React, { useState, useEffect } from 'react';
import { Settings, Clock, Play, Save, X, Key } from 'lucide-react';
import { settingsApi } from '../../services/api';

/**
 * 설정 모달
 */
const SettingsModal = ({ isOpen, onClose }) => {
    const [settings, setSettings] = useState({
        fred_api_key: '',
        auto_analysis_enabled: false,
        auto_analysis_hour: 8,
        auto_analysis_minute: 0
    });
    const [loading, setLoading] = useState(false);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState(null);
    const [schedulerStatus, setSchedulerStatus] = useState(null);

    useEffect(() => {
        if (isOpen) {
            loadSettings();
            loadSchedulerStatus();
        }
    }, [isOpen]);

    const loadSettings = async () => {
        setLoading(true);
        try {
            const res = await settingsApi.get();
            setSettings({
                fred_api_key: '',
                auto_analysis_enabled: res.data.auto_analysis_enabled,
                auto_analysis_hour: res.data.auto_analysis_hour,
                auto_analysis_minute: res.data.auto_analysis_minute,
                fred_api_key_set: res.data.fred_api_key_set
            });
        } catch (err) {
            console.error('설정 로드 실패:', err);
        }
        setLoading(false);
    };

    const loadSchedulerStatus = async () => {
        try {
            const res = await settingsApi.getSchedulerStatus();
            setSchedulerStatus(res.data);
        } catch (err) {
            console.error('스케줄러 상태 조회 실패:', err);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        setMessage(null);
        try {
            const payload = {};

            if (settings.fred_api_key) {
                payload.fred_api_key = settings.fred_api_key;
            }

            payload.auto_analysis_enabled = settings.auto_analysis_enabled;
            payload.auto_analysis_hour = settings.auto_analysis_hour;
            payload.auto_analysis_minute = settings.auto_analysis_minute;

            const res = await settingsApi.update(payload);
            setMessage({ type: 'success', text: res.data.message });
            loadSchedulerStatus();
        } catch (err) {
            setMessage({ type: 'error', text: '설정 저장 실패' });
        }
        setSaving(false);
    };

    const handleRunNow = async () => {
        setMessage(null);
        try {
            const res = await settingsApi.runAnalysis();
            setMessage({ type: 'success', text: res.data.message });
        } catch (err) {
            setMessage({ type: 'error', text: '분석 실행 실패' });
        }
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50">
            <div className="bg-terminal-surface border border-terminal-border rounded-lg w-full max-w-lg mx-4">
                {/* 헤더 */}
                <div className="flex items-center justify-between p-4 border-b border-terminal-border">
                    <div className="flex items-center gap-2">
                        <Settings className="w-5 h-5 text-terminal-accent" />
                        <span className="font-semibold">설정</span>
                    </div>
                    <button onClick={onClose} className="p-1 hover:bg-terminal-bg rounded">
                        <X className="w-5 h-5 text-terminal-muted" />
                    </button>
                </div>

                {/* 내용 */}
                <div className="p-4 space-y-6">
                    {loading ? (
                        <div className="flex items-center justify-center py-8">
                            <div className="loading-spinner w-6 h-6"></div>
                        </div>
                    ) : (
                        <>
                            {/* FRED API 키 */}
                            <div>
                                <label className="flex items-center gap-2 text-sm font-medium mb-2">
                                    <Key className="w-4 h-4 text-terminal-accent" />
                                    FRED API 키
                                    {settings.fred_api_key_set && (
                                        <span className="text-xs text-terminal-success">(설정됨)</span>
                                    )}
                                </label>
                                <input
                                    type="password"
                                    value={settings.fred_api_key}
                                    onChange={(e) => setSettings({ ...settings, fred_api_key: e.target.value })}
                                    placeholder={settings.fred_api_key_set ? "새 키로 변경하려면 입력" : "FRED API 키 입력"}
                                    className="terminal-input"
                                />
                                <p className="text-terminal-muted text-xs mt-1">
                                    <a
                                        href="https://fred.stlouisfed.org/docs/api/api_key.html"
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="text-terminal-accent hover:underline"
                                    >
                                        여기서 무료 API 키를 발급받으세요
                                    </a>
                                </p>
                            </div>

                            {/* 자동 분석 설정 */}
                            <div>
                                <label className="flex items-center gap-2 text-sm font-medium mb-3">
                                    <Clock className="w-4 h-4 text-terminal-accent" />
                                    모델 학습 설정
                                </label>

                                <div className="space-y-3">
                                    {/* 수동/자동 토글 */}
                                    <div className="flex items-center gap-4">
                                        <label className="flex items-center gap-2 cursor-pointer">
                                            <input
                                                type="radio"
                                                checked={!settings.auto_analysis_enabled}
                                                onChange={() => setSettings({ ...settings, auto_analysis_enabled: false })}
                                                className="text-terminal-accent"
                                            />
                                            <span className="text-sm">수동 학습</span>
                                        </label>
                                        <label className="flex items-center gap-2 cursor-pointer">
                                            <input
                                                type="radio"
                                                checked={settings.auto_analysis_enabled}
                                                onChange={() => setSettings({ ...settings, auto_analysis_enabled: true })}
                                                className="text-terminal-accent"
                                            />
                                            <span className="text-sm">자동 학습</span>
                                        </label>
                                    </div>

                                    {/* 자동 학습 시간 */}
                                    {settings.auto_analysis_enabled && (
                                        <div className="flex items-center gap-2 bg-terminal-bg p-3 rounded">
                                            <span className="text-sm text-terminal-muted">실행 시간:</span>
                                            <select
                                                value={settings.auto_analysis_hour}
                                                onChange={(e) => setSettings({ ...settings, auto_analysis_hour: parseInt(e.target.value) })}
                                                className="terminal-input w-20"
                                            >
                                                {Array.from({ length: 24 }, (_, i) => (
                                                    <option key={i} value={i}>{i.toString().padStart(2, '0')}시</option>
                                                ))}
                                            </select>
                                            <select
                                                value={settings.auto_analysis_minute}
                                                onChange={(e) => setSettings({ ...settings, auto_analysis_minute: parseInt(e.target.value) })}
                                                className="terminal-input w-20"
                                            >
                                                {[0, 15, 30, 45].map((m) => (
                                                    <option key={m} value={m}>{m.toString().padStart(2, '0')}분</option>
                                                ))}
                                            </select>
                                        </div>
                                    )}

                                    {/* 스케줄러 상태 */}
                                    {schedulerStatus && (
                                        <div className="text-xs text-terminal-muted">
                                            스케줄러 상태: {schedulerStatus.running ? (
                                                <span className="text-terminal-success">
                                                    실행 중 (다음 실행: {schedulerStatus.jobs[0]?.next_run})
                                                </span>
                                            ) : (
                                                <span className="text-terminal-warning">중지됨</span>
                                            )}
                                        </div>
                                    )}
                                </div>
                            </div>

                            {/* 즉시 실행 버튼 */}
                            <button
                                onClick={handleRunNow}
                                className="w-full btn-primary flex items-center justify-center gap-2"
                            >
                                <Play className="w-4 h-4" />
                                🔄 지금 분석 실행
                            </button>

                            {/* 메시지 */}
                            {message && (
                                <div className={`p-3 rounded text-sm ${message.type === 'success'
                                        ? 'bg-terminal-success/20 text-terminal-success'
                                        : 'bg-terminal-danger/20 text-terminal-danger'
                                    }`}>
                                    {message.text}
                                </div>
                            )}
                        </>
                    )}
                </div>

                {/* 푸터 */}
                <div className="flex justify-end gap-2 p-4 border-t border-terminal-border">
                    <button onClick={onClose} className="px-4 py-2 text-terminal-muted hover:text-terminal-text">
                        취소
                    </button>
                    <button
                        onClick={handleSave}
                        disabled={saving}
                        className="btn-primary flex items-center gap-2"
                    >
                        {saving ? (
                            <div className="loading-spinner w-4 h-4"></div>
                        ) : (
                            <Save className="w-4 h-4" />
                        )}
                        저장
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SettingsModal;
