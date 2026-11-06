/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./apps/**/templates/**/*.html",
    "./apps/**/forms.py",
    "./apps/**/views.py",
    "./static/js/**/*.js",
  ],
  theme: {
    screens: {
      xs: '390px',
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px',
    },
    extend: {
      colors: {
        ink: {
          950: '#07070A',
          900: '#0D0D11',
          800: '#15151B',
          700: '#1F1F27',
          500: '#5B5C66',
        },
        silver: {
          300: '#B8BAC2',
          100: '#E9EAEE',
        },
        paper: '#F6F6F8',
        brand: {
          red: {
            100: '#FDE7E8',
            500: '#F23B44',
            600: '#E10F1A',
            700: '#B90C15',
          },
          green: {
            whatsapp: '#25D366',
          },
        },
        status: {
          success: '#16A34A',
          warning: '#F59E0B',
        },
      },
      fontFamily: {
        heading: ['"Playfair Display"', 'Georgia', 'serif'],
        sans: ['"Manrope"', 'system-ui', '-apple-system', 'sans-serif'],
      },
      borderRadius: {
        card: '14px',
        media: '20px',
      },
      maxWidth: {
        container: '1280px',
      },
    },
  },
  plugins: [],
}
