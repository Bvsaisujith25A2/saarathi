import os
import django
import sys
import logging

# Add project root to path
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.services import MapplsService
from temples.models import Temple

# Configure logging to see output
logging.basicConfig(level=logging.INFO)

def verify():
    print("Testing DB Connection...")
    try:
        count = Temple.objects.count()
        print(f"Success! DB Connected. Temple count: {count}")
    except Exception as e:
        print(f"FAILED to connect to DB: {e}")
        return

    print("Initializing MapplsService...")
    service = MapplsService()
    
    print("\nTesting Token Fetching...")
    # This should now fetch a real token dynamically
    try:
        token = service._get_access_token()
        print(f"Success! Token received: {token[:10]}...")
    except Exception as e:
        print(f"FAILED to fetch token: {e}")
        return

    print("\nTesting Nearby Search (Tirupati)...")
    try:
        results = service.fetch_tirupati_temples(radius_km=2)
        print(f"Success! Found {len(results)} temples.")
        for t in results[:3]:
            print(f" - {t['name']} ({t['distance_m']}m)")
    except Exception as e:
        print(f"FAILED to fetch temples: {e}")

if __name__ == "__main__":
    verify()
