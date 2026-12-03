/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
      },
      colors: {
        navy: {
          950: "#091A32",
          900: "#0F294A",
          800: "#163A66",
          700: "#1E4E86",
          100: "#E6EEF8",
          50: "#F2F6FB",
        },
        teal: {
          700: "#0F766E",
          600: "#0D9488",
          100: "#CCFBF1",
          50: "#F0FDFA",
        },
      },
    },
  },
  plugins: [],
};
