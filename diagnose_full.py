
import requests
import os
import environ
from pathlib import Path

# Initialize environ
BASE_DIR = Path(__file__).resolve().parent
env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

def diagnose():
    print("--- DIAGNOSTIC START ---")
    client_id = env("MAPPLS_CLIENT_ID", default="").strip("'")
    client_secret = env("MAPPLS_CLIENT_SECRET", default="").strip("'")

    # 1. Get Token
    print("1. Fetching Token...")
    token_url = "https://outpost.mappls.com/api/security/oauth/token"
    try:
        resp = requests.post(token_url, data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret
        }, timeout=10)
        
        if resp.status_code != 200:
            print(f"FAILED to get token: {resp.status_code} {resp.text}")
            return
            
        token = resp.json().get("access_token")
        print(f"SUCCESS. Token: {token[:10]}...")
    except Exception as e:
        print(f"EXCEPTION getting token: {e}")
        return

    # 2. Test Atlas (Bearer)
    print("\n2. Testing Atlas API (Bearer Header)...")
    url = "https://atlas.mappls.com/api/places/nearby/json"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"keywords": "temple", "refLocation": "13.6288,79.4192", "radius": 1000}
    try:
        r = requests.get(url, headers=headers, params=params)
        print(f"Status: {r.status_code}")
        print(f"Response: {r.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

    # 3. Test Atlas (Query Param)
    print("\n3. Testing Atlas API (Query Param)...")
    try:
        params["access_token"] = token
        r = requests.get(url, params=params) # No header
        print(f"Status: {r.status_code}")
        print(f"Response: {r.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    diagnose()
