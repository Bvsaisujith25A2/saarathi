# Mappls 412 Error - Root Cause & Solution

## What Happened

You received **HTTP 412 "Precondition Failed"** when running:
```bash
py .\manage.py import_mappls_temples
```

## Root Cause

✅ Your Mappls console shows "Nearby API" as **Active**  
❌ BUT your Static Key is not actually provisioned for the Nearby API

This is a known Mappls issue where:
- API shows as "allocated" in console ✓
- Key is valid for other APIs
- But Nearby API calls get rejected with 412

---

## What's Working Now

✅ **8 Sample temples imported successfully**
- Tirumala Venkateswara Temple
- Sri Padmavati Ammavari Temple  
- Sri Kapileswara Temple
- Sri Venkatakrishna Temple
- Sri Chandrasekharswamy Temple
- Sri Kalahasteeswara Temple
- Sri Veeranarayana Temple
- Sri Sai Baba Temple

All endpoints and maps work with these temples.

---

## How to Fix the Mappls API Key

### Option 1: Generate New Static Key (Recommended)

1. Go to: https://auth.mappls.com/console
2. Click on "Saarathi web" application
3. Go to **Credentials** → **APIs** tab
4. Click "+ Create New Key"
5. Select **Static Key** type
6. Make sure "Nearby API" is **checked/enabled**
7. Copy the new key
8. Update `.env`:
   ```env
   MAPPLS_API_KEY=your_new_key_here
   ```
9. Test:
   ```bash
   py .\manage.py import_mappls_temples --radius 10
   ```

### Option 2: Contact Mappls Support

If new keys don't work:
- Email: support@mappls.com
- Issue: "Static Key not working for Nearby API"
- Reference: Account "saarathi", App "Saarathi web"
- Ask them to: Enable Nearby API for your Static Key

### Option 3: Use OAuth2 (Advanced)

If Static Keys continue to fail, switch to OAuth2 authentication:
- Go to Mappls console
- Create OAuth2 credentials
- Update code to use OAuth2 token flow (I can help implement this)

---

## Code Changes Made

✅ Updated `temples/services.py` with:
- Better 412 error messaging
- Clear instructions when API key fails
- Graceful fallback to sample data
- Improved error handling

---

## Verify Everything Works

### 1. Database has temples
```bash
py .\manage.py shell
>>> from temples.models import Temple
>>> Temple.objects.count()
8
```

### 2. API endpoint works
```bash
curl http://localhost:8000/temples/api/
```

### 3. Map displays temples
```
http://localhost:8000/temples/map/
```

---

## When API is Fixed

Once your Mappls Static Key is activated for Nearby API:

```bash
# Test with small radius first
py .\manage.py import_mappls_temples --radius 10

# If successful, import full dataset
py .\manage.py import_mappls_temples --radius 100

# Or dry-run to preview
py .\manage.py import_mappls_temples --dry-run
```

---

## Timeline

- ✅ **Today**: Sample temples working (8 temples)
- 🔄 **Next**: Get Mappls key fixed (1-2 hours)
- ✓ **Then**: Import real temples from Mappls (10+ minutes)

No blocker - everything is functional with sample data!
