/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                // 블룸버그 터미널 스타일 색상
                'terminal': {
                    'bg': '#1a1a2e',
                    'surface': '#16213e',
                    'border': '#0f3460',
                    'text': '#e1e1e1',
                    'muted': '#7f8c8d',
                    'accent': '#00d4ff',
                    'success': '#00ff88',
                    'danger': '#ff4757',
                    'warning': '#ffa502',
                }
            },
            fontFamily: {
                'mono': ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace'],
            },
            animation: {
                'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
                'ticker': 'ticker 20s linear infinite',
            },
            keyframes: {
                'pulse-glow': {
                    '0%, 100%': { opacity: 1 },
                    '50%': { opacity: 0.7 },
                },
                'ticker': {
                    '0%': { transform: 'translateX(0%)' },
                    '100%': { transform: 'translateX(-50%)' },
                }
            }
        },
    },
    plugins: [],
}
