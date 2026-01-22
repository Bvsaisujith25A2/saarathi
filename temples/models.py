from django.db import models


class Temple(models.Model):
    """Model to store temple information"""
    
    name = models.CharField(max_length=255, unique=True, db_index=True)
    description = models.TextField(blank=True, null=True)
    address = models.TextField()
    latitude = models.FloatField()
    longitude = models.FloatField()
    
    # Google Places information
    google_place_id = models.CharField(max_length=255, unique=True, blank=True, null=True)
    google_rating = models.FloatField(default=0.0, blank=True, null=True)
    google_reviews_count = models.IntegerField(default=0, blank=True, null=True)
    google_phone = models.CharField(max_length=20, blank=True, null=True)
    google_website = models.URLField(blank=True, null=True)
    google_opening_hours = models.JSONField(blank=True, null=True)
    
    # Mappls information
    mappls_id = models.CharField(max_length=255, unique=True, blank=True, null=True, db_index=True)
    
    # Verification
    is_verified = models.BooleanField(default=False, help_text="Admin verified temple")
    is_featured = models.BooleanField(default=False)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Image
    image = models.ImageField(upload_to='temples/', blank=True, null=True)
    
    class Meta:
        ordering = ['-is_verified', '-is_featured', 'name']
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['is_verified', 'is_featured']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_rating_display(self):
        """Display rating with stars"""
        return f"⭐ {self.google_rating}" if self.google_rating else "Not rated"


class TempleReview(models.Model):
    """Model to store user reviews for temples"""
    
    temple = models.ForeignKey(Temple, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['temple', 'user']
    
    def __str__(self):
        return f"{self.temple.name} - {self.user.username} ({self.rating}★)"
