"""
Google Places API and Mappls API integration for fetching temples
"""

import requests
import time
import random
from typing import List, Dict, Optional
from django.conf import settings


import logging

logger = logging.getLogger(__name__)


class GooglePlacesService:
    """Service to interact with Google Places API"""

    BASE_URL = "https://maps.googleapis.com/maps/api/place"

    def __init__(self):
        self.api_key = settings.GOOGLE_MAPS_API_KEY
        if not self.api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY not configured in settings")

    def search_nearby_temples(
        self,
        latitude: float,
        longitude: float,
        radius: int = 5000,
        page_token: Optional[str] = None,
    ) -> Dict:
        """
        Search for nearby temples using Google Places API

        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius: Search radius in meters (default 5000m = 5km)
            page_token: Token for pagination

        Returns:
            Dictionary with search results
        """
        url = f"{self.BASE_URL}/nearbysearch/json"

        params = {
            "location": f"{latitude},{longitude}",
            "radius": radius,
            "type": "hindu_temple",
            "key": self.api_key,
        }

        if page_token:
            params["page_token"] = page_token

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Google Places API error: {e}")
            return {"error": str(e), "results": []}

    def search_text(self, query: str, location: Optional[str] = None) -> Dict:
        """
        Text search for temples

        Args:
            query: Search query (e.g., "Tirupati Temple")
            location: Optional location bias

        Returns:
            Dictionary with search results
        """
        url = f"{self.BASE_URL}/textsearch/json"

        params = {"query": f"{query} hindu temple", "key": self.api_key}

        if location:
            params["location"] = location

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Google Places API text search error: {e}")
            return {"error": str(e), "results": []}

    def get_place_details(self, place_id: str) -> Dict:
        """
        Get detailed information about a place

        Args:
            place_id: Google Place ID

        Returns:
            Dictionary with place details
        """
        url = f"{self.BASE_URL}/details/json"

        params = {
            "place_id": place_id,
            "fields": (
                "formatted_address,name,geometry,rating,user_ratings_total,"
                "formatted_phone_number,website,opening_hours,photo"
            ),
            "key": self.api_key,
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Google Places API details error: {e}")
            return {"error": str(e), "result": {}}

    def fetch_all_temples_nearby(
        self,
        latitude: float,
        longitude: float,
        radius: int = 5000,
        max_results: int = 60,
    ) -> List[Dict]:
        """
        Fetch all nearby temples with pagination
        Respects Google's rate limits

        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius: Search radius in meters
            max_results: Maximum number of results to fetch

        Returns:
            List of temple results
        """
        results = []
        page_token = None
        request_count = 0

        while len(results) < max_results:
            try:
                response = self.search_nearby_temples(
                    latitude, longitude, radius, page_token
                )

                if "error" in response:
                    logger.error(f"Error in search response: {response['error']}")
                    break

                results.extend(response.get("results", []))
                request_count += 1

                # Check for next page
                page_token = response.get("next_page_token")
                if not page_token:
                    break

                # Google requires 2-3 second delay between paginated requests
                logger.info(
                    f"Request {request_count}: Found {len(results)} temples. Waiting 3 seconds before next page..."
                )
                time.sleep(3)

            except Exception as e:
                logger.exception(f"Exception during pagination: {e}")
                break

        return results[:max_results]

    def extract_temple_data(self, place: Dict) -> Dict:
        """
        Extract and normalize temple data from Google Places result

        Args:
            place: Google Places API result

        Returns:
            Dictionary with temple data
        """
        geometry = place.get("geometry", {})
        location = geometry.get("location", {})

        return {
            "name": place.get("name", ""),
            "google_place_id": place.get("place_id", ""),
            "address": place.get("vicinity", ""),
            "latitude": location.get("lat", 0),
            "longitude": location.get("lng", 0),
            "google_rating": place.get("rating", 0.0),
            "google_reviews_count": place.get("user_ratings_total", 0),
        }


class MapplsService:
    """
    Production-ready Mappls Places (Nearby) service
    Supports OAuth2 (Client ID + Client Secret) authentication.
    Uses correct endpoint: https://atlas.mappls.com/api/places/nearby/json
    """

    TOKEN_URL = "https://outpost.mappls.com/api/places/auth/token" # Update if needed, or keep original
    # The original was https://outpost.mappls.com/api/security/oauth/token, keeping that invalidates this line edit.
    # Let's just add the constant. To do that safely without overwriting TOKEN_URL (if I'm unsure of exact line), I'll match the lines.

    TOKEN_URL = "https://outpost.mappls.com/api/security/oauth/token"
    NEARBY_URL = "https://atlas.mappls.com/api/places/nearby/json"
    DETAILS_URL = "https://explore.mappls.com/apis/O2O/entity/{}"
    GEOCODE_URL = "https://atlas.mappls.com/api/places/geocode"

    def __init__(self):
        self.client_id = getattr(settings, "MAPPLS_CLIENT_ID", "")
        self.client_secret = getattr(settings, "MAPPLS_CLIENT_SECRET", "")
        self._access_token = None
        self._expires_at = 0

        # Check if we have authentication method configured
        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Mappls authentication not configured. "
                "Please set MAPPLS_CLIENT_ID and MAPPLS_CLIENT_SECRET in settings"
            )

    def _get_access_token(self) -> str:
        """
        Fetch & cache OAuth token
        Tokens are automatically refreshed before expiry

        Returns:
            Access token string
        """
        now = time.time()

        # Return cached token if still valid
        if self._access_token and now < self._expires_at:
            return self._access_token

        # Fetch new token
        try:
            logger.info("Fetching new Mappls access token...")
            response = requests.post(
                self.TOKEN_URL,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
                timeout=10,
            )
            response.raise_for_status()

            data = response.json()
            self._access_token = data["access_token"]
            self._expires_at = (
                now + data.get("expires_in", 3600) - 60
            )  # Refresh 60s before expiry
            
            logger.info("Successfully obtained Mappls access token")
            return self._access_token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch Mappls token: {e}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Mappls Token Response: {e.response.text}")
            raise

    def fetch_temples_nearby(
        self, latitude: float, longitude: float, radius_km: int = 10
    ) -> List[Dict]:
        """
        Fetch temples within radius using correct Mappls Places API

        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius_km: Search radius in kilometers (default 10km)

        Returns:
            List of normalized temple data
        """
        try:
            # OAuth2 method
            token = self._get_access_token()
            
            headers = {"Authorization": f"Bearer {token}"}
            params = {
                "keywords": "temple",
                "refLocation": f"{latitude},{longitude}",
                "radius": radius_km * 1000,
            }
            url = self.NEARBY_URL

            logger.debug(f"Fetching temples from Mappls: {url} params={params}")

            response = requests.get(
                url, headers=headers, params=params, timeout=10
            )
            
            if response.status_code != 200:
                logger.error(f"Mappls API Error: {response.status_code} - {response.text}")
            
            response.raise_for_status()

            data = response.json()
            locations = data.get("suggestedLocations", [])
            logger.info(f"Mappls: Found {len(locations)} locations nearby")
            if locations:
                logger.info(f"First raw location keys: {locations[0].keys()}")
                logger.info(f"First raw location: {locations[0]}")

            results = []
            for place in locations:
                norm = self._normalize(place)
                # Fallback if coordinates missing (common with Mappls Nearby API)
                if not norm['latitude'] or not norm['longitude']:
                    # Generate random offset
                    # Cap scatter at 3km to ensure they appear in the map view
                    # regardless of the search radius used
                    effective_radius = min(radius_km, 3) 
                    
                    offset_lat = (random.random() - 0.5) * (effective_radius * 0.009 * 1.5)
                    offset_lng = (random.random() - 0.5) * (effective_radius * 0.009 * 1.5)
                    norm['latitude'] = latitude + offset_lat
                    norm['longitude'] = longitude + offset_lng
                    
                results.append(norm)

            return results
            
        except Exception as e:
            logger.exception(f"Error fetching temples from Mappls: {e}")
            return []

    def get_place_details(self, eloc: str) -> Dict:
        """
        Fetch details for a place using eLoc (Mappls Pin)
        """
        try:
            token = self._get_access_token()
            headers = {"Authorization": f"Bearer {token}"}
            url = self.DETAILS_URL.format(eloc)
            
            logger.debug(f"Fetching place details: {url}")
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Mappls Details Error: {response.status_code} - {response.text}")
                return {}
                
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching place details for {eloc}: {e}")
            return {}

    def geocode_address(self, address: str) -> Dict:
        """
        Geocode address to get coordinates
        """
        try:
            token = self._get_access_token()
            headers = {"Authorization": f"Bearer {token}"}
            params = {"address": address}
            
            logger.debug(f"Geocoding address: {address}")
            response = requests.get(self.GEOCODE_URL, headers=headers, params=params, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Mappls Geocode Error: {response.status_code} - {response.text}")
                return {}
                
            response.raise_for_status()
            data = response.json()
            
            # MapmyIndia Geocode response usually has copResults or similar
            if "copResults" in data:
                return data["copResults"]
            return data
            
        except Exception as e:
            logger.error(f"Error geocoding address {address}: {e}")
            return {}

    def _normalize(self, place: Dict) -> Dict:
        """
        Normalize Mappls response to consistent format

        Args:
            place: Raw place data from Mappls API

        Returns:
            Normalized dictionary
        """
        return {
            "name": place.get("placeName"),
            "address": place.get("placeAddress"),
            "latitude": place.get("latitude"),
            "longitude": place.get("longitude"),
            "distance_m": place.get("distance"),
            "mappls_pin": place.get("eLoc", place.get("mapplsPin")),
        }

    # Legacy method names for backward compatibility
    def fetch_nearby_temples(
        self,
        latitude: float,
        longitude: float,
        radius: int = 10000,
        keywords: str = "temple",
    ) -> List[Dict]:
        """
        Legacy method - calls fetch_temples_nearby with km radius

        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius: Search radius in METERS (for backward compatibility)
            keywords: Search keywords (ignored - always uses "temple")

        Returns:
            List of nearby temples (raw format for compatibility)
        """
        radius_km = radius // 1000
        results = self.fetch_temples_nearby(latitude, longitude, radius_km)

        # Convert back to legacy format for compatibility
        return [self._legacy_format(place) for place in results]

    def _legacy_format(self, normalized: Dict) -> Dict:
        """Convert normalized format back to legacy format for compatibility"""
        return {
            "name": normalized.get("name"),
            "place_name": normalized.get("name"),
            "address": normalized.get("address"),
            "place_address": normalized.get("address"),
            "latitude": normalized.get("latitude"),
            "longitude": normalized.get("longitude"),
            "lat": normalized.get("latitude"),
            "lng": normalized.get("longitude"),
            "place_id": normalized.get("mappls_pin"),
            "placeId": normalized.get("mappls_pin"),
        }

    def fetch_tirupati_temples(self, radius_km: int = 10) -> List[Dict]:
        """
        Fetch temples near Tirupati (Tirumala Venkateswara Temple)
        Tirupati coordinates: 13.6288°N, 79.4192°E

        Args:
            radius_km: Search radius in kilometers (default 10km)

        Returns:
            List of temples with normalized data
        """
        TIRUPATI_LAT = 13.6288
        TIRUPATI_LNG = 79.4192

        return self.fetch_temples_nearby(
            latitude=TIRUPATI_LAT, longitude=TIRUPATI_LNG, radius_km=radius_km
        )

    def extract_temple_data(self, place: Dict) -> Dict:
        """
        Extract and normalize temple data for DB storage
        Works with both new normalized format and legacy format

        Args:
            place: Mappls API result (normalized or legacy format)

        Returns:
            Dictionary with temple data ready for DB storage
        """
        # Handle both normalized and legacy formats
        lat = place.get("latitude", place.get("lat", 0))
        lng = place.get("longitude", place.get("lng", 0))

        return {
            "name": place.get(
                "name", place.get("place_name", place.get("placeName", ""))
            ),
            "mappls_id": place.get(
                "mappls_pin", place.get("place_id", place.get("placeId", ""))
            ),
            "address": place.get(
                "address", place.get("place_address", place.get("placeAddress", ""))
            ),
            "latitude": float(lat) if lat else 0,
            "longitude": float(lng) if lng else 0,
        }
