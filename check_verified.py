import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.models import Temple

total = Temple.objects.count()
verified = Temple.objects.filter(is_verified=True).count()
print(f"Total Temples: {total}")
print(f"Verified Temples: {verified}")
