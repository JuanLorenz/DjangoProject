from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect

from .models import Group, GroupInvitation, GroupMembership, Task, TaskCompletion


@login_required
def create_group(request):
    if request.method == 'POST':
        group_name = request.POST.get('group_name', '').strip()
        invited_username = request.POST.get('invited_username', '').strip()

        if group_name:
            group = Group.objects.create(
                group_name=group_name,
                admin=request.user
            )

            GroupMembership.objects.create(
                user=request.user,
                group=group
            )

            messages.success(request, f'Group "{group_name}" created successfully!')

            if invited_username:
                try:
                    invited_user = User.objects.get(username__iexact=invited_username)

                    if invited_user == request.user:
                        messages.warning(request, "You are already the admin of this group.")
                    else:
                        GroupInvitation.objects.create(
                            group=group,
                            invited_user=invited_user
                        )
                        messages.success(request, f'Invitation sent to {invited_user.username}!')
                except User.DoesNotExist:
                    messages.error(request, f'User "{invited_username}" was not found.')

    return redirect('home')


@login_required
def join_group(request):
    if request.method == 'POST':
        invite_code = request.POST.get('invite_code', '').strip().upper()

        if invite_code:
            try:
                group = Group.objects.get(invite_code=invite_code)

                already_member = GroupMembership.objects.filter(
                    user=request.user,
                    group=group
                ).exists()

                if already_member:
                    messages.info(request, f'You are already a member of {group.group_name}.')
                else:
                    GroupMembership.objects.create(
                        user=request.user,
                        group=group
                    )

                    GroupInvitation.objects.filter(
                        group=group,
                        invited_user=request.user
                    ).update(accepted=True)

                    messages.success(request, f'Successfully joined {group.group_name}!')

            except Group.DoesNotExist:
                messages.error(request, 'Invalid invitation code. Please check and try again.')

    return redirect('home')


@login_required
def accept_invitation(request, invitation_id):
    if request.method == 'POST':
        invitation = get_object_or_404(
            GroupInvitation,
            id=invitation_id,
            invited_user=request.user,
            accepted=False
        )

        GroupMembership.objects.get_or_create(
            user=request.user,
            group=invitation.group
        )

        invitation.accepted = True
        invitation.save()

        messages.success(request, f'Joined {invitation.group.group_name}!')

    return redirect('home')


@login_required
def decline_invitation(request, invitation_id):
    if request.method == 'POST':
        invitation = get_object_or_404(
            GroupInvitation,
            id=invitation_id,
            invited_user=request.user
        )

        invitation.delete()
        messages.info(request, 'Invitation declined.')

    return redirect('home')


@login_required
def create_task(request, group_id):
    if request.method == 'POST':
        group = get_object_or_404(Group, id=group_id)

        if group.admin != request.user:
            messages.error(request, "Only the group admin can create tasks.")
            return redirect('home')

        task_name = request.POST.get('task_name', '').strip()
        deadline = request.POST.get('deadline', '').strip()

        if task_name and deadline:
            Task.objects.create(
                group=group,
                task=task_name,
                deadline=deadline
            )
            messages.success(request, f'Task "{task_name}" created successfully!')
        else:
            messages.error(request, 'Please provide both a task name and deadline.')

    return redirect('home')


@login_required
def toggle_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)

        is_member = GroupMembership.objects.filter(
            user=request.user,
            group=task.group
        ).exists()

        if not is_member:
            messages.error(request, "You are not a member of this group.")
            return redirect('home')

        completion = TaskCompletion.objects.filter(
            user=request.user,
            task=task
        )

        if completion.exists():
            completion.delete()
        else:
            TaskCompletion.objects.create(
                user=request.user,
                task=task
            )

    return redirect('home')