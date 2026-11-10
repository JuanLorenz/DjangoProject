from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.groups.models import GroupInvitation, GroupMembership, TaskCompletion


@login_required
def home(request):
    membership = GroupMembership.objects.filter(
        user=request.user
    ).select_related('group').first()

    invitation = GroupInvitation.objects.filter(
        invited_user=request.user,
        accepted=False
    ).select_related('group').first()

    total_tasks = 0
    completed_task_ids = set()
    completed_count = 0
    progress_percentage = 0

    if membership:
        tasks = membership.group.tasks.all()
        total_tasks = tasks.count()

        completed_task_ids = set(
            TaskCompletion.objects.filter(
                user=request.user,
                task__group=membership.group
            ).values_list('task_id', flat=True)
        )

        completed_count = len(completed_task_ids)

        if total_tasks > 0:
            progress_percentage = int((completed_count / total_tasks) * 100)

    return render(
        request,
        'home/home.html',
        {
            'membership': membership,
            'invitation': invitation,
            'completed_task_ids': completed_task_ids,
            'total_tasks': total_tasks,
            'completed_count': completed_count,
            'progress_percentage': progress_percentage,
        }
    )


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def user_profile(request):
    return render(request, 'user_profile.html')


@login_required
def user_settings(request):
    return render(request, 'user_settings.html')