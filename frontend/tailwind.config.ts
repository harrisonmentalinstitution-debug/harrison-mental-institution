import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Deep Blue, Soft Green, White, Light Gray palette
        brand: {
          50: "#eef4fb",
          100: "#d6e5f5",
          200: "#adc9ea",
          300: "#7ba7db",
          400: "#4a82c8",
          500: "#2b63ad",
          600: "#1d4d8f",
          700: "#173d72",
          800: "#0b3a67",
          900: "#0a2c4d",
        },
        soft: {
          50: "#edf9f3",
          100: "#d3f0e2",
          200: "#a7e1c6",
          300: "#72cca4",
          400: "#3fb082",
          500: "#1a936f",
          600: "#137a5c",
          700: "#11614a",
          800: "#104d3c",
          900: "#0d3f32",
        },
        cloud: {
          50: "#f8fafc",
          100: "#f1f5f9",
          200: "#e2e8f0",
          300: "#cbd5e1",
          400: "#94a3b8",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
        display: ["var(--font-display)", "system-ui", "sans-serif"],
      },
      borderRadius: {
        xl: "1rem",
        "2xl": "1.25rem",
        "3xl": "1.75rem",
      },
      boxShadow: {
        soft: "0 8px 30px rgba(2, 6, 23, 0.06)",
        glow: "0 10px 40px rgba(26, 147, 111, 0.18)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        shimmer: {
          "100%": { transform: "translateX(100%)" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.5s ease-out both",
      },
    },
  },
  plugins: [],
};

export default config;
