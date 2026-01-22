"""
Test alternative Mappls endpoints to find one that works
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

import requests
from django.conf import settings

print("=" * 70)
print("TESTING ALTERNATIVE MAPPLS ENDPOINTS")
print("=" * 70)

# Get OAuth token first
TOKEN_URL = "https://outpost.mappls.com/api/security/oauth/token"
response = requests.post(
    TOKEN_URL,
    data={
        "grant_type": "client_credentials",
        "client_id": settings.MAPPLS_CLIENT_ID,
        "client_secret": settings.MAPPLS_CLIENT_SECRET,
    }
)
access_token = response.json()["access_token"]
print(f"✓ Got access token: {access_token[:30]}...\n")

# Test different endpoint variations
ENDPOINTS = [
    {
        "name": "Atlas API (current)",
        "url": "https://atlas.mappls.com/api/places/nearby/json",
        "params": {"keywords": "temple", "refLocation": "13.6288,79.4192", "radius": 10000}
    },
    {
        "name": "APIs.mappls.com - Nearby",
        "url": "https://apis.mappls.com/advancedmaps/v1/nearby",
        "params": {"keywords": "temple", "refLocation": "13.6288,79.4192", "radius": 10000}
    },
    {
        "name": "APIs.mappls.com - Places (with lat/lng)",
        "url": "https://apis.mappls.com/advancedmaps/v1/nearby",
        "params": {"keywords": "temple", "lat": 13.6288, "lng": 79.4192, "radius": 10000}
    },
]

for endpoint in ENDPOINTS:
    print(f"📍 Testing: {endpoint['name']}")
    print(f"   URL: {endpoint['url']}")
    print("-" * 70)
    
    try:
        response = requests.get(
            endpoint['url'],
            headers={"Authorization": f"Bearer {access_token}"},
            params=endpoint['params'],
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response keys: {list(data.keys())}")
            
            # Try different result keys
            results = (
                data.get("suggestedLocations") or 
                data.get("results") or 
                data.get("data") or
                []
            )
            
            print(f"   ✅ SUCCESS! Found {len(results)} results")
            if results:
                print(f"   First result keys: {list(results[0].keys())[:5]}")
            print()
        else:
            error_msg = response.text[:200]
            print(f"   ❌ Error: {error_msg}")
            print()
            
    except Exception as e:
        print(f"   ❌ Exception: {str(e)}\n")

print("=" * 70)
