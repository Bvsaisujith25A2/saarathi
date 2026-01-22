import requests
import os

# Read from .env manually
with open(".env", "r") as f:
    for line in f:
        if line.startswith("MAPPLS_CLIENT_ID="):
            client_id = line.split("=", 1)[1].strip()
        elif line.startswith("MAPPLS_CLIENT_SECRET="):
            client_secret = line.split("=", 1)[1].strip()

print("Testing Mappls OAuth2...")
print(f"Client ID: {client_id[:30]}...")
print(f"Client Secret: {client_secret[:30]}...")

# Get OAuth token
token_url = "https://outpost.mappls.com/api/security/oauth/token"
print(f"\nFetching token from: {token_url}")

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
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get("access_token")
        print(f"\nSuccess! Access Token: {access_token[:50]}...")

        # Now test the Nearby API
        print("\n\nTesting Nearby API...")
        nearby_url = "https://atlas.mappls.com/api/places/nearby/json"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {
            "keywords": "temple",
            "refLocation": "13.6288,79.4192",
            "radius": 5000,
        }

        response = requests.get(nearby_url, headers=headers, params=params, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}")

        if response.status_code == 200:
            data = response.json()
            count = len(data.get("suggestedLocations", []))
            print(f"\nSuccess! Found {count} temples")
            if count > 0:
                print(f"First temple: {data['suggestedLocations'][0]}")
        else:
            print(f"\nError with Nearby API")
    else:
        print(f"\nFailed to get OAuth token")

except Exception as e:
    print(f"Exception: {e}")
