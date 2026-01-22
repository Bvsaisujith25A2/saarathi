from django.urls import path
from . import views

app_name = 'temples'

urlpatterns = [
    # Web views
    path('', views.TempleListView.as_view(), name='list'),
    path('<int:pk>/', views.TempleDetailView.as_view(), name='detail'),
    path('map/', views.temples_map, name='map'),
    
    # API endpoints
    path('api/', views.api_temples_list, name='api_list'),
    path('api/<int:pk>/', views.api_temple_detail, name='api_detail'),
    path('api/mappls/nearby', views.api_mappls_temples_nearby, name='api_mappls_nearby'),
]
