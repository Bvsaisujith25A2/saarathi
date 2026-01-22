# 🏛️ Saarathi Temples Integration - Google Places API Setup

This guide covers the complete setup of the Google Places API integration for fetching and displaying temples.

## 📋 Table of Contents

1. [Setup Google Maps API](#setup)
2. [Configure Django](#configure-django)
3. [Fetch Temples](#fetch-temples)
4. [Usage](#usage)
5. [API Reference](#api-reference)

---

## 🔐 Setup Google Maps API {#setup}

### 1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project: `Saarathi` or similar
3. Enable these APIs:
   - ✅ **Places API**
   - ✅ **Maps JavaScript API**
   - ✅ **Geocoding API**

### 2. Create API Key

1. Go to **Credentials** in Google Cloud Console
2. Click **Create Credentials** → **API Key**
3. Copy your API key (looks like: `AIzaSy...`)
4. Restrict it to:
   - Application restrictions: **HTTP referrers**
   - Enter your domain: `localhost:8000`, `yourdomain.com`
   - API restrictions: Select the 3 APIs above

### 3. Add to Django

Create/update `.env` file:

```env
GOOGLE_MAPS_API_KEY=AIzaSy_YOUR_API_KEY_HERE
```

✔ Django settings.py already configured to read this!

---

## ⚙️ Configure Django {#configure-django}

✅ **Already done in this setup:**

- `temples` app registered in `INSTALLED_APPS`
- `GOOGLE_MAPS_API_KEY` setting added
- Models created with Google Place data fields
- Admin interface configured
- URLs and views setup

### If setting up manually:

Add to `saarathi/settings.py`:
```python
INSTALLED_APPS = [
    # ...
    'temples',
]

GOOGLE_MAPS_API_KEY = env('GOOGLE_MAPS_API_KEY', default='')
```

---

## 🔍 Fetch Temples {#fetch-temples}

### Option 1: Fetch by Region/Coordinates

```bash
# Fetch temples near Varanasi (28°C, 77°E)
uv run python manage.py fetch_temples --latitude 25.3201 --longitude 82.9850 --radius 10000

# Fetch temples with custom max results
uv run python manage.py fetch_temples --latitude 25.3201 --longitude 82.9850 --max-results 100
```

### Option 2: Fetch by City Name

```bash
# Search for temples in Varanasi
uv run python manage.py fetch_temples --city "Varanasi"

# Search for temples in Agra
uv run python manage.py fetch_temples --city "Agra"
```

### Option 3: Fetch All India (Multiple Regions)

```bash
# Create a script to fetch temples from multiple regions
# temples/management/commands/fetch_temples_bulk.py (create if needed)

# Major temple locations in India
uv run python manage.py fetch_temples --city "Varanasi"
uv run python manage.py fetch_temples --city "Agra"
uv run python manage.py fetch_temples --city "Tirupati"
```

---

## 📊 Expected Output

```
Searching temples in Varanasi...
Connected to Google Places API
✓ Created: Kashi Vishwanath Temple
✓ Created: Sankat Mochan Temple
  Updated: Annapurna Temple
✓ Created: Durga Temple

📊 Summary:
✓ Created: 15
✓ Updated: 5
⚠ Skipped: 2
Total processed: 22
```

---

## 🎯 Usage {#usage}

### Admin Interface

1. Go to `/admin/temples/temple/`
2. Review fetched temples (all start as `is_verified=False`)
3. Check the temple details from Google
4. Mark as `is_verified=True` to show on frontend
5. Mark as `is_featured=True` for homepage display

### Frontend URLs

| URL | Purpose |
|-----|---------|
| `/temples/` | List all verified temples |
| `/temples/<id>/` | Temple detail page with map |
| `/temples/map/` | Interactive map of all temples |
| `/temples/api/temples/` | API endpoint for AJAX |

### Python API

```python
from temples.models import Temple
from temples.services import GooglePlacesService

# Get all verified temples
temples = Temple.objects.filter(is_verified=True)

# Search temples near a location
service = GooglePlacesService()
results = service.fetch_all_temples_nearby(
    latitude=25.3201,
    longitude=82.9850,
    radius=5000,
    max_results=60
)

# Extract data
for place in results:
    data = service.extract_temple_data(place)
    print(data)
```

---

## 🔌 API Reference {#api-reference}

### GooglePlacesService

#### `search_nearby_temples(latitude, longitude, radius=5000, page_token=None)`

Search for temples near a location.

**Parameters:**
- `latitude` (float): Center latitude
- `longitude` (float): Center longitude
- `radius` (int): Search radius in meters (max 50000)
- `page_token` (str, optional): Pagination token

**Returns:** Dictionary with `results` array and `next_page_token`

**Example:**
```python
service = GooglePlacesService()
response = service.search_nearby_temples(25.3201, 82.9850, 5000)
temples = response['results']
```

#### `search_text(query, location=None)`

Text search for temples.

**Parameters:**
- `query` (str): Search query
- `location` (str, optional): Location bias

**Returns:** Dictionary with results

**Example:**
```python
service = GooglePlacesService()
response = service.search_text("Tirupati Temple")
```

#### `get_place_details(place_id)`

Get detailed information about a place.

**Parameters:**
- `place_id` (str): Google Place ID

**Returns:** Dictionary with detailed place information

**Example:**
```python
details = service.get_place_details('ChIJIQBpAG2dOjkRSKZVV_A9UxE')
```

#### `fetch_all_temples_nearby(latitude, longitude, radius=5000, max_results=60)`

Fetch all temples with automatic pagination and rate limiting.

**Parameters:**
- `latitude` (float): Center latitude
- `longitude` (float): Center longitude
- `radius` (int): Search radius in meters
- `max_results` (int): Maximum results to fetch

**Returns:** List of temple results

**Example:**
```python
all_temples = service.fetch_all_temples_nearby(
    25.3201, 82.9850, 
    radius=10000, 
    max_results=100
)
```

#### `extract_temple_data(place)`

Extract and normalize temple data from Google Places result.

**Parameters:**
- `place` (dict): Google Places API result

**Returns:** Dictionary with normalized temple data

---

## 📍 Temple Coordinates

Common temple locations to fetch:

| City | Latitude | Longitude | Region |
|------|----------|-----------|--------|
| Varanasi | 25.3201 | 82.9850 | North |
| Agra | 27.1767 | 78.0081 | North |
| Delhi | 28.6139 | 77.2090 | North |
| Tirupati | 13.1939 | 79.8258 | South |
| Chennai | 13.0827 | 80.2707 | South |
| Mumbai | 19.0760 | 72.8777 | West |

---

## ⚙️ Troubleshooting

### API Key Not Found

```
ValueError: GOOGLE_MAPS_API_KEY not configured in settings
```

**Solution:** Add to `.env`:
```env
GOOGLE_MAPS_API_KEY=YOUR_API_KEY
```

### Rate Limit Exceeded

Google limits: 50 QPS (queries per second)

**Solution:** The `fetch_all_temples_nearby()` automatically waits 3 seconds between paginated requests. For bulk imports, space them out manually.

### Invalid API Key

```
"error": "The provided API key is invalid."
```

**Solution:**
1. Check API key in `.env`
2. Ensure API is enabled in Google Cloud Console
3. Check IP/domain restrictions

---

## 🚀 Next Steps

1. ✅ Set up Google Maps API key
2. ✅ Configure `.env` with API key
3. ✅ Run migrations: `uv run python manage.py migrate`
4. ✅ Fetch temples: `uv run python manage.py fetch_temples --city "Varanasi"`
5. ✅ Verify in admin panel
6. ✅ Access `/temples/` on frontend

---

## 📚 Resources

- [Google Places API Documentation](https://developers.google.com/maps/documentation/places/web-service)
- [Google Maps JavaScript API](https://developers.google.com/maps/documentation/javascript)
- [Places API Pricing](https://developers.google.com/maps/billing-and-pricing/pricing)

---

**Happy Temple Mapping! 🙏**
