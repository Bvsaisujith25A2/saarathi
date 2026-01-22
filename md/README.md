# 🛕 Saarathi - Your Temple Journey Guide

A Django-based temple pilgrimage guide platform with modern UI using Tailwind CSS and DaisyUI.

## Features

- 🎨 Custom Saarathi light and dark themes
- 🛕 Temple listings and information
- 🚌 Local transport booking
- 🏨 Accommodation recommendations
- 🗺️ Navigation and maps
- 👤 User profiles with avatars
- 🔐 Social authentication

## Setup Instructions

### 1. Install Python Dependencies
```bash
uv sync
```

### 2. Install Node Dependencies
```bash
npm install
```

### 3. Build Tailwind CSS
```bash
# For development (with watch mode)
npm run css:watch

# For production
npm run css:minify
```

### 4. Run Migrations
```bash
python manage.py migrate
```

### 5. Create Superuser
```bash
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```

Visit `http://localhost:8000` to see your site!

## Theme Usage

The site includes two custom themes:
- `saarathi-light` - Light theme with gold and orange accents
- `saarathi-dark` - Dark theme with warm colors

Themes can be toggled using the sun/moon icon in the navbar. The preference is saved to localStorage.

## Project Structure

```
saarathi/
├── templates/
│   ├── base.html          # Base template with header/footer
│   └── home.html          # Home page
├── static/
│   └── css/
│       └── output.css     # Compiled Tailwind CSS
├── users/                 # User management app
├── saarathi/             # Main Django project
└── manage.py
```

## Color Palette

- **Primary (Gold)**: #FFD700
- **Secondary (Orange)**: #FF8C00
- **Accent (Red)**: #FF0000
- **Neutral (Bronze)**: #5C3A00
