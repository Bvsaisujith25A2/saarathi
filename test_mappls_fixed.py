"""
Test script for corrected Mappls implementation
Tests the new endpoint and OAuth flow
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saarathi.settings')
django.setup()

from temples.services import MapplsService


def test_mappls_corrected():
    """Test the corrected Mappls implementation"""
    
    print("=" * 60)
    print("TESTING CORRECTED MAPPLS IMPLEMENTATION")
    print("=" * 60)
    
    service = MapplsService()
    
    # Test 1: Fetch temples near Tirupati (10km radius)
    print("\n📍 Test 1: Fetching temples near Tirupati (10km radius)")
    print("-" * 60)
    tirupati_temples = service.fetch_tirupati_temples(radius_km=10)
    
    print(f"✓ Found {len(tirupati_temples)} temples")
    
    if tirupati_temples:
        print("\nFirst 3 temples:")
        for i, temple in enumerate(tirupati_temples[:30], 1):
            print(f"\n{i}. {temple.get('name')}")
            print(f"   Address: {temple.get('address')}")
            print(f"   Location: {temple.get('latitude')}, {temple.get('longitude')}")
            print(f"   Distance: {temple.get('distance_m')} meters")
            print(f"   Mappls PIN: {temple.get('mappls_pin')}")
    
    # Test 2: Custom location (Delhi) with 5km radius
    print("\n\n📍 Test 2: Fetching temples in Delhi (5km radius)")
    print("-" * 60)
    delhi_temples = service.fetch_temples_nearby(
        latitude=28.6139,
        longitude=77.2090,
        radius_km=5
    )
    
    print(f"✓ Found {len(delhi_temples)} temples")
    
    if delhi_temples:
        print(f"\nFirst temple: {delhi_temples[0].get('name')}")
    
    # Test 3: Test normalized data extraction
    print("\n\n📊 Test 3: Testing extract_temple_data()")
    print("-" * 60)
    if tirupati_temples:
        normalized = service.extract_temple_data(tirupati_temples[0])
        print("Normalized data for DB:")
        for key, value in normalized.items():
            print(f"  {key}: {value}")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_mappls_corrected()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
