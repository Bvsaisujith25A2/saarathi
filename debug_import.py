
import os
import django
import sys
import traceback

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.services import MapplsService
from temples.models import Temple

def run_import():
    try:
        print("Initializing MapplsService...")
        service = MapplsService()
        print("MapplsService initialized.")
        
        radius = 10
        print(f"Fetching temples with radius={radius}km...")
        
        # Call the method
        temples = service.fetch_tirupati_temples(radius_km=radius)
        print(f"Found {len(temples)} temples.")
        
        for t in temples:
            print(f" - {t.get('name')}")
            
    except Exception:
        with open('error.txt', 'w') as f:
            traceback.print_exc(file=f)


if __name__ == "__main__":
    run_import()
