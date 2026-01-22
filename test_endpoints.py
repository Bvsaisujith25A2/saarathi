import requests

# Read credentials
with open(".env", "r") as f:
    for line in f:
        if line.startswith("MAPPLS_CLIENT_ID="):
            client_id = line.split("=", 1)[1].strip()
        elif line.startswith("MAPPLS_CLIENT_SECRET="):
            client_secret = line.split("=", 1)[1].strip()

# Get token
token_url = "https://outpost.mappls.com/api/security/oauth/token"
response = requests.post(
    token_url,
    data={
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    },
    timeout=10,
)

if response.status_code == 200:
    token_data = response.json()
    access_token = token_data.get("access_token")
    print(f"Access Token: {access_token}")

    # Try different API endpoints
    endpoints = [
        ("Nearby API", "https://atlas.mappls.com/api/places/nearby/json"),
        ("Text Search", "https://atlas.mappls.com/api/places/textsearch/json"),
        ("Geocode", "https://atlas.mappls.com/api/places/geocode"),
    ]

    for name, url in endpoints:
        print(f"\nTrying {name}: {url}")
        headers = {"Authorization": f"Bearer {access_token}"}

        if "nearby" in url:
            params = {
                "keywords": "temple",
                "refLocation": "13.6288,79.4192",
                "radius": 5000,
            }
        elif "textsearch" in url:
            params = {"query": "temple tirupati"}
        else:
            params = {"address": "Tirupati"}

        try:
            resp = requests.get(url, headers=headers, params=params, timeout=10)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print(f"SUCCESS! Response: {resp.text[:200]}")
            else:
                print(f"Error: {resp.text[:200]}")
        except Exception as e:
            print(f"Exception: {e}")
else:
    print(f"Failed to get token: {response.text}")
