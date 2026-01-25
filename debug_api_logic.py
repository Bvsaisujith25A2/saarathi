import os
import django
import sys
import math

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.models import Temple
from temples.utils import DistanceCalculator

# User coordinates from logs
USER_LAT = 13.639503236261577
USER_LNG = 79.43639188726644
RADIUS_KM = 10.0

print(f"DEBUG: Simulating API request with:")
print(f"  Lat: {USER_LAT}")
print(f"  Lng: {USER_LNG}")
print(f"  Radius: {RADIUS_KM} km")

# 1. Check Queryset
queryset = Temple.objects.all()
print(f"Total temples in DB: {queryset.count()}")

# 2. Check each temple distance
print("\nChecking distances for all temples:")
matched_count = 0
for temple in queryset:
    dist = DistanceCalculator.haversine_distance(USER_LAT, USER_LNG, temple.latitude, temple.longitude)
    print(f"  - {temple.name}:")
    print(f"      Coords: ({temple.latitude}, {temple.longitude})")
    print(f"      Distance: {dist:.4f} km")
    
    if dist <= RADIUS_KM:
        print("      [MATCH] inside radius")
        matched_count += 1
    else:
        print("      [FAIL] outside radius")

print(f"\nTotal matched temples: {matched_count}")
