from django import forms
from .models import Profile


class ProfileUpdateForm(forms.ModelForm):
    """Form for users to update profile details"""

    class Meta:
        model = Profile
        fields = ['phone_number', 'avatar']
        widgets = {
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. +1 415 555 1234',
                'inputmode': 'tel',
                'autocomplete': 'tel',
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }

    def clean_phone_number(self):
        """Allow digits with common formatting while rejecting invalid chars"""
        phone = (self.cleaned_data.get('phone_number') or '').strip()

        if not phone:
            return ''

        allowed_chars = set('0123456789+ -()')
        if any(char not in allowed_chars for char in phone):
            raise forms.ValidationError("Phone number can only contain digits, spaces, +, -, and parentheses")

        digit_count = sum(char.isdigit() for char in phone)
        if digit_count < 7:
            raise forms.ValidationError("Phone number seems too short")

        return phone

    def clean_avatar(self):
        """Validate uploaded image"""
        avatar = self.cleaned_data.get('avatar')

        if avatar:
            if hasattr(avatar, 'content_type'):
                if avatar.size > 5 * 1024 * 1024:
                    raise forms.ValidationError("Image size must be less than 5MB")

                allowed_formats = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
                if avatar.content_type not in allowed_formats:
                    raise forms.ValidationError("Only JPEG, PNG, GIF, and WebP images are allowed")

        return avatar
