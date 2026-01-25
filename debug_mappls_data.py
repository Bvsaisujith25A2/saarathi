import os
import django
import sys
import json

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.services import MapplsService
import logging

logging.basicConfig(level=logging.INFO)


service = MapplsService()
print("Fetching Tirupati temples...")
results = service.fetch_tirupati_temples(radius_km=10)
if results:
    first_eloc = results[0]['mappls_pin']
    if first_eloc:
        print(f"\n[{first_eloc}] Testing eLoc endpoints...")
        import requests
        token = service._get_access_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        print(f"Testing Geocoding with eLoc: {first_eloc}")
        # Method 1: Geocode the eLoc string
        geo_eloc = service.geocode_address(first_eloc)
        print("Geocode 'eLoc' result:")
        print(json.dumps(geo_eloc, indent=2))
        
        # Method 2: Geocode the address string again, but look for hidden fields
        endpoints = [
            f"https://atlas.mappls.com/api/places/place_detail?eloc={first_eloc}",
            f"https://atlas.mappls.com/api/places/details/{first_eloc}",
            f"https://atlas.mappls.com/api/places/{first_eloc}/details",
        ]
        
        for url in endpoints:
            print(f"\nTesting: {url}")
            try:
                resp = requests.get(url, headers=headers)
                print(f"Status: {resp.status_code}")
                if resp.status_code == 200:
                    print("Response keys:", resp.json().keys())
                    print("Full response:", json.dumps(resp.json(), indent=2))
                else:
                    print("Error:", resp.text)
            except Exception as e:
                print(f"Exception: {e}")
