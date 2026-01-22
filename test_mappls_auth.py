"""
Test script to verify Mappls API authentication
Run: uv run python test_mappls_auth.py
"""

import requests
import os
import environ

# Initialize environ
env = environ.Env()
# Read .env file
environ.Env.read_env(".env")


def test_rest_api_key():
    """Test with REST API Key (Static Key)"""
    api_key = os.getenv("MAPPLS_API_KEY", "")

    if not api_key:
        print("❌ MAPPLS_API_KEY not found in .env")
        return False

    print(f"✓ Found API Key: {api_key[:10]}...")

    # Test Nearby API
    url = "https://atlas.mappls.com/api/places/nearby/json"
    params = {
        "keywords": "temple",
        "refLocation": "13.6288,79.4192",  # Tirupati
        "radius": 5000,  # 5km
    }

    # Try method 1: access_token in URL
    print("\n📍 Testing Method 1: access_token in URL...")
    try:
        response = requests.get(
            f"{url}?access_token={api_key}", params=params, timeout=10
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}")
        if response.status_code == 200:
            data = response.json()
            count = len(data.get("suggestedLocations", []))
            print(f"✅ SUCCESS! Found {count} temples")
            return True
    except Exception as e:
        print(f"❌ Error: {e}")

    # Try method 2: access_token in params
    print("\n📍 Testing Method 2: access_token in params...")
    try:
        params["access_token"] = api_key
        response = requests.get(url, params=params, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}")
        if response.status_code == 200:
            data = response.json()
            count = len(data.get("suggestedLocations", []))
            print(f"✅ SUCCESS! Found {count} temples")
            return True
    except Exception as e:
        print(f"❌ Error: {e}")

    return False


def test_oauth2():
    """Test with OAuth2 credentials"""
    client_id = os.getenv("MAPPLS_CLIENT_ID", "")
    client_secret = os.getenv("MAPPLS_CLIENT_SECRET", "")

    if not client_id or not client_secret:
        print("\n❌ MAPPLS_CLIENT_ID or MAPPLS_CLIENT_SECRET not found in .env")
        print("   You need OAuth2 credentials from Mappls console")
        return False

    print(f"\n✓ Found Client ID: {client_id[:10]}...")
    print(f"✓ Found Client Secret: {client_secret[:10]}...")

    # Get OAuth token
    token_url = "https://outpost.mappls.com/api/security/oauth/token"
    print("\n📍 Getting OAuth2 token...")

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
        print(f"Token Status Code: {response.status_code}")

        if response.status_code != 200:
            print(f"❌ Token Error: {response.text}")
            return False

        token_data = response.json()
        access_token = token_data.get("access_token")
        print(f"✅ Got access token: {access_token[:20]}...")

        # Test Nearby API with token
        nearby_url = "https://atlas.mappls.com/api/places/nearby/json"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {
            "keywords": "temple",
            "refLocation": "13.6288,79.4192",
            "radius": 5000,
        }

        print("\n📍 Testing Nearby API with OAuth2...")
        response = requests.get(nearby_url, headers=headers, params=params, timeout=10)
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            count = len(data.get("suggestedLocations", []))
            print(f"✅ SUCCESS! Found {count} temples")
            if count > 0:
                print(
                    f"\nFirst temple: {data['suggestedLocations'][0].get('placeName')}"
                )
            return True
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Exception: {e}")

    return False


if __name__ == "__main__":
    print("=" * 60)
    print("🛕 Mappls API Authentication Test")
    print("=" * 60)

    # Test REST API Key
    rest_success = test_rest_api_key()

    # Test OAuth2
    oauth_success = test_oauth2()

    print("\n" + "=" * 60)
    print("📊 Summary:")
    print(f"  REST API Key: {'✅ Working' if rest_success else '❌ Failed'}")
    print(f"  OAuth2:       {'✅ Working' if oauth_success else '❌ Failed'}")
    print("=" * 60)

    if not rest_success and not oauth_success:
        print("\n💡 Next Steps:")
        print(
            "   1. Go to https://auth.mappls.com/console/#/home/dashboard/applications"
        )
        print("   2. Find your 'Saarathi' application")
        print("   3. Look for 'Client ID' and 'Client Secret' (OAuth2 credentials)")
        print("   4. Add them to .env file:")
        print("      MAPPLS_CLIENT_ID=your_client_id")
        print("      MAPPLS_CLIENT_SECRET=your_client_secret")
