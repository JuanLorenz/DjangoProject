from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def user_profile(request):
    return render(request, 'user_profile/user_profile.html', {
        'user': request.user
    })