
import requests
import os
import environ
from pathlib import Path

# Initialize environ
BASE_DIR = Path(__file__).resolve().parent
env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

def test_legacy():
    api_key = env("MAPPLS_API_KEY", default="")
    print(f"Testing Key: {api_key}")
    
    # Try Legacy URL structure
    # https://apis.mapmyindia.com/advancedmaps/v1/<key>/nearby_search
    url = f"https://apis.mapmyindia.com/advancedmaps/v1/{api_key}/nearby_search"
    
    params = {
        "keywords": "temple",
        "refLocation": "13.6288,79.4192",
    }
    
    print(f"Requesting: {url}")
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_legacy()
