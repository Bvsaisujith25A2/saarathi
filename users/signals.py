from django.dispatch import receiver
from django.db.models.signals import post_save
from allauth.socialaccount.signals import social_account_added
from allauth.socialaccount.models import SocialAccount
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
import requests
import uuid
from .models import Profile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a profile when a new user is created"""
    if created:
        Profile.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the profile when user is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()


def download_google_avatar(picture_url):
    """
    Download Google profile photo and save to media folder.
    
    Args:
        picture_url: High-resolution Google image URL
        
    Returns:
        File object or None
    """
    try:
        # Convert URL to high-resolution
        high_res_url = picture_url.replace("=s96-c", "=s400-c")
        
        # Download the image
        response = requests.get(high_res_url, timeout=10)
        response.raise_for_status()
        
        # Generate filename
        filename = f"avatars/google_{uuid.uuid4().hex[:8]}.jpg"
        
        # Save to media storage
        path = default_storage.save(filename, ContentFile(response.content))
        return path
    except Exception as e:
        print(f"Error downloading Google avatar: {e}")
        return None


@receiver(social_account_added)
def save_google_avatar_hybrid(request, sociallogin, **kwargs):
    """
    Hybrid avatar saving:
    1. Download Google photo to media folder
    2. Store URL as fallback
    
    When user later uploads their own photo, it replaces the Google one.
    """
    user = sociallogin.user
    
    if sociallogin.account.provider == "google":
        picture_url = sociallogin.account.extra_data.get("picture")
        
        if picture_url:
            # Get or create user profile
            profile, _ = Profile.objects.get_or_create(user=user)
            
            # Only download if user hasn't uploaded their own photo yet
            if not profile.avatar:
                # Convert to high-resolution
                high_res_url = picture_url.replace("=s96-c", "=s400-c")
                
                # Download and save to media folder
                avatar_path = download_google_avatar(picture_url)
                if avatar_path:
                    profile.avatar = avatar_path
                
                # Keep URL as fallback
                profile.avatar_url = high_res_url
                profile.save()


def get_google_avatar(user):
    """
    Get user's avatar with fallback logic.
    
    Priority:
    1. Uploaded image (user's own photo)
    2. Downloaded Google photo (media file)
    3. Google URL fallback
    
    Returns the proper media URL or external URL.
    """
    try:
        if hasattr(user, 'profile'):
            # If user has uploaded their own photo
            if user.profile.avatar:
                return user.profile.avatar.url
            
            # Fallback to saved Google URL
            if user.profile.avatar_url:
                return user.profile.avatar_url
        
        # Last resort: fetch from SocialAccount
        social = SocialAccount.objects.get(user=user, provider="google")
        picture_url = social.extra_data.get("picture")
        
        if picture_url:
            return picture_url.replace("=s96-c", "=s400-c")
        
        return None
    except SocialAccount.DoesNotExist:
        return None
