/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        frostrek: {
          blue: "#2563EB",
          dark: "#0F172A",
          muted: "#1E293B",
        }
      }
    },
  },
  plugins: [],
}
