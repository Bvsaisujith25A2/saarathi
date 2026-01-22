# Temple Import Guide

## Current Status

- ✅ Map pages support user location toggle via `.env`
- ✅ Default radius: 10 km (configurable by user)
- ⚠️ Temples data: Currently limited to Tirupati region

## Expanding Temple Database Across India

### Method 1: Import from Multiple Cities (Recommended)

Edit `temples/management/commands/import_mappls_temples.py` to support multiple cities:

```bash
# Run for different regions
python manage.py import_mappls_temples --city tirupati --radius 50
python manage.py import_mappls_temples --city bengaluru --radius 50
python manage.py import_mappls_temples --city delhi --radius 50
python manage.py import_mappls_temples --city mumbai --radius 50
python manage.py import_mappls_temples --city hyderabad --radius 50
python manage.py import_mappls_temples --city madras --radius 50
python manage.py import_mappls_temples --city varanasi --radius 50
python manage.py import_mappls_temples --city pune --radius 50
```

### Method 2: Use National Grid (Advanced)

Create a grid-based import across India with 5x5 degree latitude/longitude squares:

- India spans approximately 8-35°N, 68-97°E
- Divide into manageable chunks
- Run Mappls API for each chunk

### Current Settings

**`.env` Configuration:**

```env
USE_USER_LOCATION=true    # Toggle user location detection
```

**`settings.py` Access:**

```python
from django.conf import settings
USE_USER_LOCATION = settings.USE_USER_LOCATION
```

## Quick Setup

1. **Enable/Disable User Location:**
   ```env
   USE_USER_LOCATION=true      # Use GPS location + 10km default
   USE_USER_LOCATION=false     # Show Tirupati area temples by default
   ```

2. **Restart Django:**
   ```bash
   py manage.py runserver
   ```

## Next Steps

To get more temples:

1. Identify major temple cities/regions
2. Create migration script to import from multiple Mappls API calls
3. Consider batch import from Mappls REST API with grid coordinates

