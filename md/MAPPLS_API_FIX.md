# Mappls API Issue - 412 Error

## Problem
Your current Mappls API key returns **412 Precondition Failed** error.

## Root Cause
The REST API key in `.env` is either:
- ❌ Expired
- ❌ Invalid for the Nearby API endpoint
- ❌ Not activated for Advanced Maps API

## Solution

### Get Valid Mappls API Key

1. **Go to**: https://apis.mappls.com/console/
2. **Sign in** (or create account)
3. **Create new project** or select existing
4. **Get API keys**:
   - REST API Key (for server-side)
   - Grant access to "Nearby Search API"
5. **Update `.env`**:
   ```env
   MAPPLS_API_KEY=your_new_valid_key_here
   ```

### Alternative: Use Mappls OAuth2

If REST API doesn't work, you may need OAuth2 tokens:

```python
# Add to services.py
MAPPLS_CLIENT_ID = settings.MAPPLS_CLIENT_ID
MAPPLS_CLIENT_SECRET = settings.MAPPLS_CLIENT_SECRET

def get_access_token(self):
    url = "https://outpost.mappls.com/api/security/oauth/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": self.client_id,
        "client_secret": self.client_secret
    }
    response = requests.post(url, data=data)
    return response.json()['access_token']
```

## Current Workaround

The map **will still work** with your existing temples in the database. Just can't fetch new ones from Mappls until the key is fixed.

## Test Your Key

Run this command to test:
```bash
py .\manage.py import_mappls_temples --radius 10
```

Should see:
- ✅ `✓ Found X temples from Mappls` (success)
- ❌ `Status Code: 412` (key invalid)

