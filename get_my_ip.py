"""
Quick script to get your current IP address
"""
import requests

print("=" * 60)
print("GETTING YOUR CURRENT IP ADDRESS")
print("=" * 60)

try:
    # Method 1: ipify
    response = requests.get("https://api.ipify.org?format=json", timeout=5)
    if response.status_code == 200:
        ip = response.json()["ip"]
        print(f"\n✓ Your Public IP: {ip}")
        print(f"\n📋 Copy this IP and add it to Mappls whitelist:")
        print(f"   {ip}")
        print()
except:
    pass

try:
    # Method 2: Alternative
    response = requests.get("https://checkip.amazonaws.com/", timeout=5)
    if response.status_code == 200:
        ip = response.text.strip()
        print(f"✓ Confirmed IP: {ip}")
except:
    pass

print("\n" + "=" * 60)
print("ACTION: Add this IP to your Mappls dashboard")
print("URL: https://apis.mappls.com/console/")
print("=" * 60)
