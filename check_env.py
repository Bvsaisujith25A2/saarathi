
import os
import django
import sys
import environ
from pathlib import Path

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent
env = environ.Env()
environ.Env.read_env(env_file=BASE_DIR / '.env')

print(f"CLIENT_ID: {env('MAPPLS_CLIENT_ID', default='Not Set')}")
print(f"CLIENT_SECRET: {env('MAPPLS_CLIENT_SECRET', default='Not Set')}")

# Check length/content
cid = env('MAPPLS_CLIENT_ID', default='')
sec = env('MAPPLS_CLIENT_SECRET', default='')
print(f"ID starts with quote? {cid.startswith("'")}")
print(f"ID ends with quote? {cid.endswith("'")}")
