"""
Distance calculation utilities for temple proximity features
Uses Haversine formula for calculating distances between coordinates
"""

from math import radians, cos, sin, asin, sqrt
from django.db.models import F, FloatField, Func, Value
from django.db.models.expressions import RawSQL


class DistanceCalculator:
    """Calculate distances between geographic coordinates"""
    
    EARTH_RADIUS_KM = 6371  # Earth's radius in kilometers
    EARTH_RADIUS_M = 6371000  # Earth's radius in meters
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate distance between two coordinates using Haversine formula
        
        Args:
            lat1, lon1: First coordinate (latitude, longitude)
            lat2, lon2: Second coordinate (latitude, longitude)
        
        Returns:
            Distance in kilometers
        """
        # Convert to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))
        
        return DistanceCalculator.EARTH_RADIUS_KM * c
    
    @staticmethod
    def get_temples_within_radius(queryset, latitude: float, longitude: float, radius_km: float):
        """
        Filter temples within radius from a given point using database distance calculation
        More efficient than Python-based filtering for large datasets
        
        Args:
            queryset: Django Temple queryset
            latitude: Center latitude
            longitude: Center longitude
            radius_km: Search radius in kilometers
        
        Returns:
            Filtered queryset with distance annotation
        """
        # PostgreSQL-specific distance calculation
        # For SQLite, use Python-based filtering instead
        try:
            from django.contrib.gis.db.models.functions import Distance
            from django.contrib.gis.geos import Point
            
            point = Point(longitude, latitude)
            return queryset.annotate(
                distance=Distance('point', point)
            ).filter(
                distance__lte=radius_km * 1000  # Convert km to meters
            ).order_by('distance')
        except ImportError:
            # Fallback for non-GIS databases
            return DistanceCalculator._filter_with_python(
                queryset, latitude, longitude, radius_km
            )
    
    @staticmethod
    def _filter_with_python(queryset, latitude: float, longitude: float, radius_km: float):
        """
        Python-based filtering for non-GIS databases
        Slower but works with SQLite
        """
        temples = []
        for temple in queryset:
            distance = DistanceCalculator.haversine_distance(
                latitude, longitude, temple.latitude, temple.longitude
            )
            if distance <= radius_km:
                temple.distance = distance
                temples.append(temple)
        
        # Sort by distance
        temples.sort(key=lambda t: t.distance)
        return temples
    
    @staticmethod
    def get_nearby_temples(queryset, latitude: float, longitude: float, max_results: int = 10):
        """
        Get N nearest temples from a given point
        
        Args:
            queryset: Django Temple queryset
            latitude: Center latitude
            longitude: Center longitude
            max_results: Maximum number of results to return
        
        Returns:
            List of temples sorted by distance
        """
        temples = []
        for temple in queryset:
            distance = DistanceCalculator.haversine_distance(
                latitude, longitude, temple.latitude, temple.longitude
            )
            temple.distance = distance
            temples.append(temple)
        
        # Sort by distance and return top N
        temples.sort(key=lambda t: t.distance)
        return temples[:max_results]
