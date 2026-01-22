
import requests
import os
import environ
from pathlib import Path

# Initialize environ
BASE_DIR = Path(__file__).resolve().parent
env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

def test_oauth2():
    print("Testing OAuth2...")
    client_id = env("MAPPLS_CLIENT_ID", default="")
    client_secret = env("MAPPLS_CLIENT_SECRET", default="")

    if not client_id or not client_secret:
        print("MISSING CREDENTIALS")
        return

    # Get OAuth token
    token_url = "https://outpost.mappls.com/api/security/oauth/token"
    print("Getting token...")
    
    try:
        response = requests.post(
            token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            timeout=10,
        )
        print(f"Token Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Token Error: {response.text}")
            return

        token_data = response.json()
        access_token = token_data.get("access_token")
        print("Got token.")

        # Test Nearby API with token
        nearby_url = "https://atlas.mappls.com/api/places/nearby/json"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {
            "keywords": "temple",
            "refLocation": "13.6288,79.4192",
            "radius": 5000,
        }

        print("Testing Nearby API...")
        response = requests.get(nearby_url, headers=headers, params=params, timeout=10)
        print(f"Nearby Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")

    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_oauth2()
