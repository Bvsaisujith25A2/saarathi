from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
from .models import Temple, TempleReview
from .utils import DistanceCalculator
from .services import MapplsService


class TempleListView(ListView):
    """Display list of temples"""
    model = Temple
    template_name = 'temples/temple_list.html'
    context_object_name = 'temples'
    paginate_by = 20
    queryset = Temple.objects.filter(is_verified=True).order_by('-is_featured', 'name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_year'] = timezone.now().year
        return context


class TempleDetailView(DetailView):
    """Display temple detail with map"""
    model = Temple
    template_name = 'temples/temple_detail.html'
    context_object_name = 'temple'
    slug_field = 'id'
    slug_url_kwarg = 'pk'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        temple = self.object
        context['reviews'] = temple.reviews.all()
        context['current_year'] = timezone.now().year
        return context


def temples_map(request):
    """Display all temples on map"""
    temples = Temple.objects.filter(is_verified=True).values(
        'id', 'name', 'latitude', 'longitude', 'google_rating', 'address'
    )
    
    context = {
        'temples': temples,
        'temples_json': list(temples),
        'mappls_key': settings.MAPPLS_API_KEY,
        'current_year': timezone.now().year,
        'show_verified_only': settings.MAP_SHOW_VERIFIED_ONLY,
    }
    return render(request, 'temples/temples_map.html', context)


@require_http_methods(["GET"])
def api_temples_list(request):
    """
    API endpoint to get temples as JSON
    
    Query Parameters:
    - lat, lng: Center point for distance calculation
    - radius: Search radius in km (default: 10)
    - verified_only: Only return verified temples (default: false - get all)
    - limit: Maximum results to return (default: 5000)
    - search: Search by temple name (partial match)
    
    Example:
        GET /temples/api/
        GET /temples/api/?lat=13.6288&lng=79.4192&radius=20
        GET /temples/api/?search=tirupati
    """
    # Get query parameters
    lat_str = request.GET.get('lat')
    lng_str = request.GET.get('lng')
    radius_str = request.GET.get('radius', '10')
    verified_only = request.GET.get('verified_only', 'false').lower() == 'true'
    limit_str = request.GET.get('limit', '5000')
    search = request.GET.get('search', '').strip()
    
    # Convert to appropriate types
    try:
        lat = float(lat_str) if lat_str else None
        lng = float(lng_str) if lng_str else None
        radius_km = float(radius_str)
        limit = int(limit_str)
    except (ValueError, TypeError):
        return JsonResponse({
            'error': 'Invalid parameter types',
            'message': 'lat, lng, and radius must be numbers'
        }, status=400)
    
    # Base queryset
    queryset = Temple.objects.all()
    
    # Filter verified if requested
    if verified_only:
        queryset = queryset.filter(is_verified=True)
    
    # Filter by search term
    if search:
        queryset = queryset.filter(name__icontains=search)
    
    # If location provided, filter by radius
    if lat is not None and lng is not None:
        temples_list = []
        for temple in queryset[:limit]:
            distance = DistanceCalculator.haversine_distance(lat, lng, temple.latitude, temple.longitude)
            if distance <= radius_km:
                temples_list.append({
                    'id': temple.id,
                    'name': temple.name,
                    'latitude': temple.latitude,
                    'longitude': temple.longitude,
                    'address': temple.address,
                    'rating': temple.google_rating,
                    'reviews_count': temple.google_reviews_count,
                    'distance_km': round(distance, 2),
                    'is_verified': temple.is_verified,
                    'is_featured': temple.is_featured,
                })
        # Sort by distance
        temples_list.sort(key=lambda x: x['distance_km'])
    else:
        # No location filter, just return temples
        temples_list = [
            {
                'id': temple.id,
                'name': temple.name,
                'latitude': temple.latitude,
                'longitude': temple.longitude,
                'address': temple.address,
                'rating': temple.google_rating,
                'reviews_count': temple.google_reviews_count,
                'distance_km': None,
                'is_verified': temple.is_verified,
                'is_featured': temple.is_featured,
            }
            for temple in queryset[:limit]
        ]
    
    return JsonResponse({
        'count': len(temples_list),
        'data': temples_list,
        'timestamp': timezone.now().isoformat(),
    })


@require_http_methods(["GET"])
def api_temple_detail(request, pk):
    """
    API endpoint to get temple detail
    
    Example:
        GET /api/temples/1/
    """
    temple = get_object_or_404(Temple, pk=pk)
    
    return JsonResponse({
        'id': temple.id,
        'name': temple.name,
        'description': temple.description,
        'latitude': temple.latitude,
        'longitude': temple.longitude,
        'address': temple.address,
        'rating': temple.google_rating,
        'reviews_count': temple.google_reviews_count,
        'phone': temple.google_phone,
        'website': temple.google_website,
        'opening_hours': temple.google_opening_hours,
        'image': temple.image.url if temple.image else None,
        'is_verified': temple.is_verified,
        'is_featured': temple.is_featured,
        'created_at': temple.created_at.isoformat(),
        'updated_at': temple.updated_at.isoformat(),
    })


def temples_api(request):
    """API endpoint to get temples data for AJAX/Maps"""
    temples = Temple.objects.filter(is_verified=True).values(
        'id', 'name', 'latitude', 'longitude', 'google_rating', 'address', 'image'
    )
    
    return JsonResponse({
        'temples': list(temples),
        'count': temples.count()
    })


@require_http_methods(["GET"])
def api_mappls_temples_nearby(request):
    """
    API endpoint to fetch temples from Mappls API with user-specified radius
    This uses the CORRECTED Mappls Places API endpoint
    
    Query Parameters:
    - lat: Latitude (required)
    - lng: Longitude (required)
    - radius: Search radius in kilometers (default: 10)
    
    Example:
        GET /api/temples/mappls/nearby?lat=13.6288&lng=79.4192&radius=10
        GET /api/temples/mappls/nearby?lat=28.6139&lng=77.2090&radius=5
    
    Returns:
        JSON with count, radius_km, and list of temples from Mappls
    """
    # Get and validate parameters
    lat_str = request.GET.get('lat')
    lng_str = request.GET.get('lng')
    radius_str = request.GET.get('radius', '10')
    
    if not lat_str or not lng_str:
        return JsonResponse({
            'error': 'Missing required parameters',
            'message': 'lat and lng are required'
        }, status=400)
    
    try:
        lat = float(lat_str)
        lng = float(lng_str)
        radius_km = int(radius_str)
        
        # Validate range
        if not (-90 <= lat <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        if not (-180 <= lng <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        if not (1 <= radius_km <= 50):
            raise ValueError("Radius must be between 1 and 50 km")
            
    except ValueError as e:
        return JsonResponse({
            'error': 'Invalid parameters',
            'message': str(e)
        }, status=400)
    
    try:
        # Use corrected Mappls service
        service = MapplsService()
        temples = service.fetch_temples_nearby(lat, lng, radius_km)
        
        return JsonResponse({
            'success': True,
            'count': len(temples),
            'radius_km': radius_km,
            'center': {'lat': lat, 'lng': lng},
            'temples': temples,
            'timestamp': timezone.now().isoformat(),
        })
        
    except Exception as e:
        return JsonResponse({
            'error': 'Mappls API error',
            'message': str(e)
        }, status=500)
