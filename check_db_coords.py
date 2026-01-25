import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.models import Temple

print(f"Checking verified temples coordinates:")
temples = Temple.objects.filter(is_verified=True)[:5]
for t in temples:
    print(f"[{t.name}]: Lat={t.latitude}, Lng={t.longitude}")
    if t.latitude == 0 or t.latitude is None:
        print("  [ERROR] Zero/Null Coordinate!")
    else:
        print("  [OK] Valid Coordinate")
