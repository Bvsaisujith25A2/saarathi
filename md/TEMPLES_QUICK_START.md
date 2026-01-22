# 🚀 Quick Start - Google Places API for Saarathi

## 5-Minute Setup

### 1. Get Google API Key
- Go to [console.cloud.google.com](https://console.cloud.google.com/)
- Create project → Enable **Places API** and **Maps JavaScript API**
- Create API Key from Credentials section

### 2. Add to Django
```bash
# Edit .env file and add:
GOOGLE_MAPS_API_KEY=AIzaSy_YOUR_KEY_HERE
```

### 3. Fetch Temples
```bash
# Try one of these:
uv run python manage.py fetch_temples --city "Varanasi"
uv run python manage.py fetch_temples --city "Agra"
uv run python manage.py fetch_temples --city "Tirupati"
```

### 4. Verify in Admin
Go to: `http://localhost:8000/admin/temples/temple/`
- Check "is_verified" checkbox to show on frontend

### 5. Access Frontend
- **Temple List**: http://localhost:8000/temples/
- **Temple Map**: http://localhost:8000/temples/map/

---

## 🎯 Key Locations

| Feature | URL |
|---------|-----|
| All Temples | `/temples/` |
| Temple Detail | `/temples/1/` |
| Interactive Map | `/temples/map/` |
| Admin Panel | `/admin/temples/temple/` |
| API Endpoint | `/temples/api/temples/` |

---

## 📊 Temple Model Structure

```
Temple
├── name (required)
├── address (required)
├── latitude, longitude (required)
├── image (optional)
├── description (optional)
├── google_place_id
├── google_rating
├── google_reviews_count
├── google_phone
├── google_website
├── google_opening_hours
├── is_verified ← Admin must enable
├── is_featured ← For homepage
└── timestamps
```

---

## 🔍 Search Commands

```bash
# By city
uv run python manage.py fetch_temples --city "Varanasi"

# By coordinates (latitude, longitude)
uv run python manage.py fetch_temples --latitude 25.3201 --longitude 82.9850

# With custom radius (in meters)
uv run python manage.py fetch_temples --latitude 25.3201 --longitude 82.9850 --radius 10000

# Custom max results
uv run python manage.py fetch_temples --city "Agra" --max-results 100
```

---

## 🗺️ Major Temple Coordinates

```
Varanasi    → 25.3201, 82.9850
Agra        → 27.1767, 78.0081  
Tirupati    → 13.1939, 79.8258
Chennai     → 13.0827, 80.2707
Delhi       → 28.6139, 77.2090
Mumbai      → 19.0760, 72.8777
Amritsar    → 31.6340, 74.8711
Rishikesh   → 30.0894, 78.2679
```

---

## 📝 Important Notes

✅ **DO:**
- Verify temples in admin before showing to users
- Mark featured temples for homepage
- Use the fetch command from terminal/cron job
- Cache data in database, don't hit API every request

❌ **DON'T:**
- Export Google data to CSV/external DB
- Show temples on non-Google maps
- Fetch temples on every user request
- Violate Google's terms of service

---

## 🆘 Common Issues

**"API Key not configured"**
→ Add `GOOGLE_MAPS_API_KEY` to `.env` and restart server

**"Invalid API key"**
→ Check key in Google Cloud Console, enable APIs

**"No temples found"**
→ Check coordinates and radius, or try a different city

**"Rate limit exceeded"**
→ Wait a bit, fetch command auto-handles delays

---

## 📖 Full Documentation

See `TEMPLES_SETUP.md` for complete reference!
