/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            fontFamily: {
                sans: ['Outfit', 'sans-serif'],
                serif: ['"Playfair Display"', 'serif'],
                urdu: ['"Noto Nastaliq Urdu"', 'serif'],
            },
            colors: {
                'rocky-gold': '#D4AF37', // Metallic Gold
                'rocky-gold-dim': '#AA8C2C',
                'rocky-black': '#0F1012', // Deep Black
                'rocky-charcoal': '#1E2025',
                'glass-dark': 'rgba(10, 10, 12, 0.75)',
                'glass-light': 'rgba(255, 255, 255, 0.08)',
                'glass-border': 'rgba(255, 255, 255, 0.08)',
            },
            backgroundImage: {
                'mountain-night': "url('https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?q=80&w=2600&auto=format&fit=crop')",
            }
        },
    },
    plugins: [],
}
