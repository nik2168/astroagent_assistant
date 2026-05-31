/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        saffron: {
          50: "#fff8f0",
          100: "#ffedd5",
          200: "#fed7aa",
          500: "#f59e0b",
          600: "#d97706",
        },
        indigo: {
          50: "#eef2ff",
          100: "#e0e7ff",
          700: "#4338ca",
          900: "#312e81",
        },
        warm: {
          50: "#faf8f5",
          100: "#f5f0e8",
          200: "#e8dfd0",
          800: "#3d3832",
          900: "#2a2622",
        },
      },
      fontFamily: {
        sans: ["Georgia", "Cambria", "Times New Roman", "serif"],
      },
    },
  },
  plugins: [],
};
