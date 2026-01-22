from django.contrib import admin
from .models import Temple, TempleReview


@admin.register(Temple)
class TempleAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'google_rating', 'is_verified', 'is_featured', 'created_at')
    list_filter = ('is_verified', 'is_featured', 'created_at')
    search_fields = ('name', 'address', 'google_place_id')
    readonly_fields = ('google_place_id', 'google_rating', 'google_reviews_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'address', 'latitude', 'longitude', 'image')
        }),
        ('Google Places Data', {
            'fields': ('google_place_id', 'google_rating', 'google_reviews_count', 'google_phone', 'google_website', 'google_opening_hours'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_verified', 'is_featured')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing object
            return self.readonly_fields
        return []


@admin.register(TempleReview)
class TempleReviewAdmin(admin.ModelAdmin):
    list_display = ('temple', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('temple__name', 'user__username', 'title')
    readonly_fields = ('created_at', 'updated_at')
