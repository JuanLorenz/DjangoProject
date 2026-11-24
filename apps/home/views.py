from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import Subquery
from django.shortcuts import redirect, render

from apps.groups.models import GroupInvitation, GroupMembership, Task, TaskCompletion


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
    group_completions = TaskCompletion.objects.none()
    pending_tasks = Task.objects.none()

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

        # IMPLEMENTATION 1: SQL JOIN (using select_related)
        # Retrieves TaskCompletion records joined with User and Task tables
        group_completions = TaskCompletion.objects.select_related(
            'user', 'task'
        ).filter(
            task__group=membership.group
        ).order_by('-completed_at')

        # IMPLEMENTATION 2: SQL SUBQUERY (using Subquery)
        # Inner query: task IDs already completed by the logged-in user
        user_completed_task_ids = TaskCompletion.objects.filter(
            user=request.user
        ).values('task_id')

        # Outer query: group tasks NOT in the completed task IDs subquery
        pending_tasks = Task.objects.filter(
            group=membership.group
        ).exclude(
            id__in=Subquery(user_completed_task_ids)
        ).order_by('deadline')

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
            'group_completions': group_completions,
            'pending_tasks': pending_tasks,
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