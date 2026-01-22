# Temple Mapping System - API & Frontend Guide

This document covers the complete temple mapping system including backend APIs and frontend Mappls integration.

## Quick Setup

### 1. Backend - Add Your Credentials to `.env`

```env
# Mappls OAuth Credentials (for one-time data import)
MAPPLS_CLIENT_ID=your_oauth_client_id
MAPPLS_CLIENT_SECRET=your_oauth_client_secret

# Mappls Static Key (for frontend map display)
MAPPLS_STATIC_KEY=your_static_key
```

**Get these from:** https://auth.mappls.com/console/

---

## Backend: One-Time Import

### Import temples from Mappls and cache them

```bash
# Preview (dry-run)
python manage.py import_mappls_temples --dry-run

# Actually import and save to database
python manage.py import_mappls_temples

# Custom radius
python manage.py import_mappls_temples --radius 150
```

**What it does:**
- ✓ Fetches temples near Tirupati (100km radius by default)
- ✓ Deduplicates using `mappls_id`
- ✓ Stores in local database forever
- ✓ Zero recurring API calls

---

## Frontend: Map View

### Route
```
GET /temples/map/
```

### What's Included
- 🗺️ Interactive Mappls map centered on Tirupati
- 🔍 Search by temple name
- 📍 Geolocation - find temples near you
- 🎯 Distance filtering (10km, 25km, 50km, 100km, 200km)
- ℹ️ Click markers for temple details
- ⭐ Color-coded markers by rating

### Features
- **Auto-locate**: Uses browser geolocation to find your position
- **Search by name**: Type temple name and search
- **Distance-based**: Filter temples within radius from your location
- **Smart markers**: 
  - Red = Rating ≥ 4.5
  - Orange = Rating ≥ 4.0
  - Yellow = Rating ≥ 3.5
  - Blue = Rating < 3.5

---

## API Endpoints

### 1. List All Temples

```
GET /temples/api/
```

**Query Parameters:**
- `lat` (float): Center latitude for distance calculation
- `lng` (float): Center longitude for distance calculation
- `radius` (int): Search radius in kilometers (default: 100)
- `verified_only` (bool): Only return verified temples (default: true)
- `limit` (int): Maximum results (default: 1000)
- `search` (str): Search by temple name (partial match)

**Examples:**

```bash
# Get all verified temples
curl "http://localhost:8000/temples/api/"

# Get temples within 50km of Tirupati
curl "http://localhost:8000/temples/api/?lat=13.6288&lng=79.4192&radius=50"

# Search for "Tirupati" within 100km
curl "http://localhost:8000/temples/api/?lat=13.6288&lng=79.4192&search=tirupati&radius=100"

# Get unverified temples too
curl "http://localhost:8000/temples/api/?verified_only=false"
```

**Response:**
```json
{
  "count": 42,
  "data": [
    {
      "id": 1,
      "name": "Tirumala Venkateswara Temple",
      "latitude": 13.6288,
      "longitude": 79.4192,
      "address": "Tirupati, Andhra Pradesh",
      "rating": 4.6,
      "reviews_count": 1250,
      "distance_km": 0.0,
      "is_verified": true,
      "is_featured": true
    },
    ...
  ],
  "timestamp": "2026-01-15T12:30:00.123456Z"
}
```

---

### 2. Get Single Temple Details

```
GET /temples/api/<id>/
```

**Example:**
```bash
curl "http://localhost:8000/temples/api/1/"
```

**Response:**
```json
{
  "id": 1,
  "name": "Tirumala Venkateswara Temple",
  "description": "One of the holiest temples...",
  "latitude": 13.6288,
  "longitude": 79.4192,
  "address": "Tirupati, Andhra Pradesh",
  "rating": 4.6,
  "reviews_count": 1250,
  "phone": "+91-877-2256262",
  "website": "https://www.tirumala.org/",
  "opening_hours": {...},
  "image": "https://...",
  "is_verified": true,
  "is_featured": true,
  "created_at": "2026-01-15T12:30:00Z",
  "updated_at": "2026-01-15T12:30:00Z"
}
```

---

## Frontend JavaScript API

### Initialize Map
```javascript
// Map loads automatically with current settings
// Requires MAPPLS_STATIC_KEY in .env
```

### Load Temples with Filters
```javascript
loadTemples({
  search: 'Tirupati',
  lat: 13.6288,
  lng: 79.4192,
  radius: 50
});
```

### Clear All Markers
```javascript
clearMarkers();
```

### Get User Location
```javascript
getUserLocation(); // Uses browser geolocation
```

---

## Geolocation Support

The map automatically requests browser permission to:
- Detect your current location
- Calculate distances from you to temples
- Filter temples by proximity

**Note:** User must allow geolocation for this to work.

---

## Database Schema

### Temple Model Fields
```python
name              # Temple name (unique)
description       # Long description
address          # Full address
latitude         # Latitude coordinate
longitude        # Longitude coordinate
google_place_id  # Google Places ID (if from Google)
mappls_id        # Mappls Place ID (from import)
google_rating    # Rating from Google
google_reviews_count  # Number of reviews
google_phone     # Phone number
google_website   # Website URL
google_opening_hours  # Opening hours JSON
image            # Temple image
is_verified      # Admin verified
is_featured      # Featured temple
created_at       # Creation timestamp
updated_at       # Last update timestamp
```

---

## Distance Calculation

The system uses the **Haversine Formula** to calculate distances:

```python
from temples.utils import DistanceCalculator

distance = DistanceCalculator.haversine_distance(
    lat1=13.6288, lng1=79.4192,
    lat2=13.7000, lng2=79.5000
)
# Returns distance in kilometers
```

---

## Admin Panel

### Mark Temples as Verified
Go to `/admin/temples/temple/` and check the `is_verified` checkbox to show temples on the public map.

### Mark as Featured
Check the `is_featured` checkbox to highlight important temples.

---

## Data Flow

```
User visits /temples/map/
    ↓
Browser loads Mappls JS SDK
    ↓
Frontend requests /temples/api/
    ↓
Django queries cached database
    ↓
Returns JSON with 100+ temples
    ↓
Frontend plots markers on Mappls map
    ↓
User searches/filters → recalculates distance → updates UI
```

---

## Performance Notes

✓ **Fast**: All data cached in local database - no repeated API calls
✓ **Scalable**: Haversine calculation works for millions of points
✓ **Accurate**: Using Mappls' high-quality Indian POI data
✓ **Zero cost**: After initial import, no recurring API charges

---

## Troubleshooting

### Map doesn't load
- Check `MAPPLS_STATIC_KEY` in `.env` is correct
- Verify domains are whitelisted in Mappls Console

### Temples not showing
- Run `python manage.py import_mappls_temples`
- Mark temples as `is_verified=True` in admin
- Check database has temples: `Temple.objects.count()`

### Geolocation not working
- User must allow browser permission
- Only works on HTTPS (or localhost for testing)

### Distance calculation off
- Haversine assumes spherical Earth (6371 km radius)
- ±0.5% error is normal

---

## Next Steps

1. ✅ Get Mappls credentials
2. ✅ Add to `.env`
3. ✅ Run import: `python manage.py import_mappls_temples`
4. ✅ Mark temples verified in admin
5. ✅ Visit `/temples/map/` to test
6. 📱 Build mobile app using same API
7. 📊 Add analytics/heatmaps
8. 🔄 Add periodic updates (monthly/quarterly)

---

## Support

- **Mappls Docs**: https://developer.mappls.com/documentation/sdk/Web/Web%20JS/
- **API Issues**: See `/api/temples/?debug=true` response
- **DB Issues**: Check Django logs for SQL errors
