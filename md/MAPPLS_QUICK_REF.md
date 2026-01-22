# Mappls API - Quick Reference

## ✅ Correct Implementation (Now Active)

### Endpoint
```
GET https://atlas.mappls.com/api/places/nearby/json
Authorization: Bearer {access_token}
```

### Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `keywords` | string | Yes | Search term (e.g., "temple") |
| `refLocation` | string | Yes | Format: "lat,lng" (e.g., "13.6288,79.4192") |
| `radius` | integer | Yes | Radius in meters |

### Response Structure
```json
{
  "suggestedLocations": [
    {
      "placeName": "Sri Venkateswara Temple",
      "placeAddress": "Tirumala, Tirupati",
      "latitude": 13.6833,
      "longitude": 79.3472,
      "distance": 5420,
      "mapplsPin": "abc123"
    }
  ]
}
```

---

## ❌ Wrong Implementation (Old - Now Fixed)

### What Was Wrong
```python
# ❌ WRONG (old code)
url = "https://apis.mappls.com/advancedmaps/v1/nearby"
params = {
    "lat": latitude,  # Wrong format
    "lng": longitude,  # Wrong format
    "keywords": "temple",
    "radius": radius
}
results = data.get('results', [])  # Wrong key
```

### Why It Failed
1. **Wrong endpoint** - `/advancedmaps/v1/nearby` is deprecated/restricted
2. **Wrong parameters** - Mappls uses `refLocation`, not separate `lat/lng`
3. **Wrong response key** - Returns `suggestedLocations`, not `results`
4. **Mixed auth** - Tried to mix OAuth + static key

---

## ✅ Fixed Implementation

```python
# ✅ CORRECT (new code)
url = "https://atlas.mappls.com/api/places/nearby/json"
params = {
    "keywords": "temple",
    "refLocation": f"{latitude},{longitude}",  # Correct format
    "radius": radius_km * 1000  # km to meters
}
headers = {
    "Authorization": f"Bearer {access_token}"  # OAuth only
}
results = data.get('suggestedLocations', [])  # Correct key
```

---

## 🧪 Test Examples

### Python (Django Shell)
```python
from temples.services import MapplsService

service = MapplsService()

# Tirupati (10km)
temples = service.fetch_temples_nearby(13.6288, 79.4192, 10)
print(f"Found: {len(temples)}")

# Delhi (5km)
temples = service.fetch_temples_nearby(28.6139, 77.2090, 5)
print(f"Found: {len(temples)}")
```

### cURL
```bash
# Get access token
curl -X POST https://outpost.mappls.com/api/security/oauth/token \
  -d "grant_type=client_credentials" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET"

# Search temples
curl -X GET "https://atlas.mappls.com/api/places/nearby/json?keywords=temple&refLocation=13.6288,79.4192&radius=10000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### JavaScript (Frontend)
```javascript
// Call Django API endpoint
fetch('/temples/api/mappls/nearby?lat=13.6288&lng=79.4192&radius=10')
  .then(res => res.json())
  .then(data => console.log(`${data.count} temples found`));
```

---

## 🔑 Key Differences

| Feature | Old (Wrong) | New (Correct) |
|---------|-------------|---------------|
| **Endpoint** | advancedmaps/v1/nearby | atlas.mappls.com/api/places/nearby/json |
| **Location param** | lat + lng separate | refLocation combined |
| **Response key** | results | suggestedLocations |
| **Auth style** | Mixed OAuth + static | Pure OAuth2 |
| **Stability** | Unstable / errors | Production stable |

---

## 📍 Common Locations for Testing

```python
LOCATIONS = {
    "tirupati": (13.6288, 79.4192),
    "delhi": (28.6139, 77.2090),
    "mumbai": (19.0760, 72.8777),
    "bangalore": (12.9716, 77.5946),
    "hyderabad": (17.3850, 78.4867),
    "chennai": (13.0827, 80.2707),
}

# Test any location
lat, lng = LOCATIONS["delhi"]
temples = service.fetch_temples_nearby(lat, lng, 5)
```

---

## 🎯 Result

✅ **Stable** - No more 412/403 errors
✅ **Accurate** - India-specific temple data
✅ **Clean** - Pure OAuth2, no confusion
✅ **Flexible** - User-defined radius (1-50km)
✅ **Fast** - Proper token caching
