import requests

# Test different authentication methods for Mappls Nearby API
rest_key = "93c4fc7ea898050b1c5dc6f5c32e7b08"

print("Testing Mappls REST API Key methods...\n")

# Method 1: Using rest_key parameter (old API style)
print("Method 1: rest_key parameter")
url = "https://atlas.mappls.com/api/places/nearby/json"
params = {
    "keywords": "temple",
    "refLocation": "13.6288,79.4192",
    "radius": 5000,
    "rest_key": rest_key,
}
try:
    response = requests.get(url, params=params, timeout=10)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:300]}\n")
except Exception as e:
    print(f"Error: {e}\n")

# Method 2: Using Authorization header with rest_key
print("Method 2: Authorization header with rest_key")
headers = {"Authorization": f"Bearer {rest_key}"}
params = {"keywords": "temple", "refLocation": "13.6288,79.4192", "radius": 5000}
try:
    response = requests.get(url, headers=headers, params=params, timeout=10)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:300]}\n")
except Exception as e:
    print(f"Error: {e}\n")

# Method 3: Check if there's an alternate endpoint
print("Method 3: Try places/textsearch with rest_key")
url2 = "https://atlas.mappls.com/api/places/textsearch/json"
params = {"query": "temple tirupati", "rest_key": rest_key}
try:
    response = requests.get(url2, params=params, timeout=10)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:300]}\n")
except Exception as e:
    print(f"Error: {e}\n")
