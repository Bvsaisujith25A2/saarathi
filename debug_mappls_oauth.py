"""
Debug OAuth token and test Mappls API access
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

import requests
from django.conf import settings

print("=" * 70)
print("DEBUGGING MAPPLS OAUTH + API ACCESS")
print("=" * 70)

# Step 1: Test OAuth token
print("\n📍 STEP 1: Testing OAuth Token Generation")
print("-" * 70)

TOKEN_URL = "https://outpost.mappls.com/api/security/oauth/token"
client_id = os.environ.get('MAPPLS_CLIENT_ID') or settings.MAPPLS_CLIENT_ID
client_secret = os.environ.get('MAPPLS_CLIENT_SECRET') or settings.MAPPLS_CLIENT_SECRET

if not client_id or not client_secret:
    print('MAPPLS_CLIENT_ID or MAPPLS_CLIENT_SECRET not set. Set them in the environment or .env to run this script.')
    raise SystemExit(1)

print(f"Client ID: {client_id[:20]}...")
print(f"Client Secret: {client_secret[:20]}...")

try:
    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        },
        timeout=10
    )
    
    print(f"\n✓ Status Code: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get("access_token")
        expires_in = token_data.get("expires_in", 0)
        
        print(f"✓ Got access token: {access_token[:30]}...")
        print(f"✓ Expires in: {expires_in} seconds")
        
        # Step 2: Test the actual API call
        print("\n📍 STEP 2: Testing Places API Call")
        print("-" * 70)
        
        NEARBY_URL = "https://atlas.mappls.com/api/places/nearby/json"
        
        headers = {
            "Authorization": f"Bearer {access_token}"
        }
        
        params = {
            "keywords": "temple",
            "refLocation": "13.6288,79.4192",
            "radius": 10000
        }
        
        print(f"URL: {NEARBY_URL}")
        print(f"Headers: Authorization: Bearer {access_token[:30]}...")
        print(f"Params: {params}")
        
        api_response = requests.get(
            NEARBY_URL,
            headers=headers,
            params=params,
            timeout=10
        )
        
        print(f"\n✓ API Status Code: {api_response.status_code}")
        
        if api_response.status_code == 200:
            data = api_response.json()
            print(f"✓ Response keys: {list(data.keys())}")
            
            locations = data.get("suggestedLocations", [])
            print(f"✓ Found {len(locations)} temples")
            
            if locations:
                print(f"\nFirst temple: {locations[0].get('placeName')}")
                print("✅ API IS WORKING!")
        else:
            print(f"❌ API Error: {api_response.status_code}")
            print(f"Response: {api_response.text[:500]}")
            
            # Try to diagnose
            if api_response.status_code == 401:
                print("\n❓ Possible issues:")
                print("  1. Token might not have permission for Places API")
                print("  2. Account might not have Places API enabled")
                print("  3. Wrong endpoint for your account tier")
            elif api_response.status_code == 403:
                print("\n❓ API might not be enabled for your account")
            
    else:
        print(f"❌ OAuth failed: {response.status_code}")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
