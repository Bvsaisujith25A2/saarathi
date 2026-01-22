from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Profile
from .forms import ProfileUpdateForm


@login_required
def profile_update(request):
    """Update user profile photo (upload or replace)"""
    profile = Profile.objects.get_or_create(user=request.user)[0]
    
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('users:update')
    else:
        form = ProfileUpdateForm(instance=profile)
    
    context = {
        'form': form,
        'profile': profile,
    }
    return render(request, 'users/profile_update.html', context)


@login_required
def profile_detail(request):
    """View user profile"""
    profile = Profile.objects.get_or_create(user=request.user)[0]
    context = {'profile': profile}
    return render(request, 'users/profile_detail.html', context)
