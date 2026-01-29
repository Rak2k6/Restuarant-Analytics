/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                dark: {
                    950: '#0a0a0a',
                    900: '#121212',
                    800: '#1f1f1f',
                    700: '#2d2d2d',
                }
            }
        },
    },
    plugins: [],
}
