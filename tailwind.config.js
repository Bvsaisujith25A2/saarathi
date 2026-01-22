/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './templates/**/*.html',
    './users/templates/**/*.html',
  ],
  theme: {
    extend: {},
  },
  plugins: [
    require('daisyui'),
  ],
  daisyui: {
    themes: [
      {
        'saarathi-light': {
          'primary': '#FFD700',
          'primary-content': '#1A1A1A',
          'secondary': '#FF8C00',
          'secondary-content': '#FFFFFF',
          'accent': '#FF0000',
          'accent-content': '#FFFFFF',
          'neutral': '#5C3A00',
          'neutral-content': '#FFFFFF',
          'base-100': '#FFFFFF',
          'base-200': '#F8F6F2',
          'base-300': '#E8DFD2',
          'base-content': '#202020',
          'info': '#3B82F6',
          'success': '#10B981',
          'warning': '#F59E0B',
          'error': '#EF4444',
        },
      },
      {
        'saarathi-dark': {
          'primary': '#FFD700',
          'primary-content': '#1A1A1A',
          'secondary': '#FF8C00',
          'secondary-content': '#1A1A1A',
          'accent': '#FF0000',
          'accent-content': '#FFFFFF',
          'neutral': '#5C3A00',
          'neutral-content': '#FFFFFF',
          'base-100': '#1A1A1A',
          'base-200': '#2D2D2D',
          'base-300': '#3D3D3D',
          'base-content': '#F8F6F2',
          'info': '#3B82F6',
          'success': '#A0522D',
          'warning': '#F59E0B',
          'error': '#FF8C00',
        },
      },
    ],
  },
}
