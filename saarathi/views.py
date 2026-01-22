from django.shortcuts import render
from django.utils import timezone


def home(request):
    """Home page view"""
    context = {
        'current_year': timezone.now().year,
    }
    return render(request, 'home.html', context)


def about(request):
    """About page view"""
    context = {
        'current_year': timezone.now().year,
    }
    return render(request, 'about.html', context)
