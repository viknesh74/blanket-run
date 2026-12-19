/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#091426',
          900: '#0F1F38',
          800: '#162B4D',
          700: '#1D3557',
          600: '#274773',
        },
        ice: {
          50: '#F4F9FD',
          100: '#EAF4FB',
          200: '#D6ECF8',
          300: '#B6DCF2',
          400: '#89C4E8',
        },
        warm: {
          50: '#FFF7ED',
          100: '#FFEDD5',
          500: '#F97316',
          600: '#EA580C',
          700: '#C2410C',
        },
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 3px 0 rgba(15, 31, 56, 0.06), 0 1px 2px -1px rgba(15, 31, 56, 0.04)',
        elevated: '0 10px 30px -10px rgba(15, 31, 56, 0.12)',
      },
    },
  },
  plugins: [],
};
