import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.models import Temple

count = Temple.objects.filter(is_verified=False).update(is_verified=True)
print(f"Updated {count} temples to Verified status.")
