#!/usr/bin/env python
"""
Quick test script to verify Mappls API key works
"""
import requests
import sys

import os
API_KEY = os.environ.get('MAPPLS_API_KEY', '')
if not API_KEY:
    print('No MAPPLS_API_KEY set in environment. Set MAPPLS_API_KEY to run this script.')
    raise SystemExit(1)

# Test 1: Nearby API
print("=" * 60)
print("TEST 1: Mappls Nearby API")
print("=" * 60)

url = f"https://apis.mappls.com/advancedmaps/v1/{API_KEY}/nearby"
params = {
    "lat": 13.6288,
    "lng": 79.4192,
    "keywords": "temple",
    "radius": 100000
}

print(f"URL: {url}")
print(f"Params: {params}\n")

try:
    r = requests.get(url, params=params, timeout=10)
    print(f"Status: {r.status_code}")
    print(f"Headers: {dict(r.headers)}\n")
    
    if r.text:
        print(f"Response:\n{r.text[:500]}")
    else:
        print("Empty response body")
    
    if r.status_code == 200:
        data = r.json()
        print(f"\n✓ API call successful!")
        print(f"Response Code: {data.get('responseCode')}")
        print(f"Results: {len(data.get('results', []))} found")
    else:
        print(f"\n✗ Error {r.status_code}")
except Exception as e:
    print(f"✗ Error: {e}")

# Test 2: Try alternative Nearby API format
print("\n" + "=" * 60)
print("TEST 2: Try Alternative Endpoint")
print("=" * 60)

url2 = f"https://apis.mappls.com/advancedmaps/v1/{API_KEY}/nearby/json"
print(f"URL: {url2}\n")

try:
    r2 = requests.get(url2, params=params, timeout=10)
    print(f"Status: {r2.status_code}")
    if r2.text:
        print(f"Response: {r2.text[:200]}")
except Exception as e:
    print(f"Error: {e}")

# Test 3: Check Geo coding API
print("\n" + "=" * 60)
print("TEST 3: Mappls Text Search API")
print("=" * 60)

url3 = f"https://apis.mappls.com/advancedmaps/v1/{API_KEY}/textsearch"
params3 = {"q": "temple tirupati"}

print(f"URL: {url3}")
print(f"Params: {params3}\n")

try:
    r3 = requests.get(url3, params=params3, timeout=10)
    print(f"Status: {r3.status_code}")
    if r3.text:
        print(f"Response: {r3.text[:300]}")
except Exception as e:
    print(f"Error: {e}")
