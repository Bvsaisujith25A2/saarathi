"""
User profile utility functions for handling Google OAuth avatars
"""
from allauth.socialaccount.models import SocialAccount
from .models import Profile


def get_google_avatar(user):
    """
    Get high-resolution Google profile photo URL for a user.
    
    Priority:
    1. Stored in user.profile.avatar (preferred)
    2. Fetched from SocialAccount extra_data (fallback)
    
    Args:
        user: Django User instance
        
    Returns:
        str: High-resolution Google image URL or None
        
    Example:
        >>> avatar_url = get_google_avatar(request.user)
        >>> # Returns: 'https://lh3.googleusercontent.com/...=s400-c'
    """
    try:
        # Try to get from Profile model first (faster, cached)
        if hasattr(user, 'profile') and user.profile.avatar:
            return user.profile.avatar
        
        # Fallback to SocialAccount if Profile doesn't have it
        social = SocialAccount.objects.get(user=user, provider="google")
        picture_url = social.extra_data.get("picture")
        
        if picture_url:
            # Ensure high resolution
            return picture_url.replace("=s96-c", "=s400-c")
        
        return None
    except SocialAccount.DoesNotExist:
        return None


def has_google_account(user):
    """
    Check if user has connected Google account.
    
    Args:
        user: Django User instance
        
    Returns:
        bool: True if user has Google OAuth connection
        
    Example:
        >>> if has_google_account(request.user):
        ...     show_google_features()
    """
    return SocialAccount.objects.filter(
        user=user, 
        provider="google"
    ).exists()


def get_user_display_name(user):
    """
    Get user display name from profile or Google data.
    
    Args:
        user: Django User instance
        
    Returns:
        str: User's display name
        
    Example:
        >>> name = get_user_display_name(request.user)
        >>> # Returns: 'John Doe' or user.first_name or 'Anonymous'
    """
    if user.first_name:
        return f"{user.first_name} {user.last_name}".strip()
    
    try:
        social = SocialAccount.objects.get(user=user, provider="google")
        return social.extra_data.get("name", user.username)
    except SocialAccount.DoesNotExist:
        return user.username
