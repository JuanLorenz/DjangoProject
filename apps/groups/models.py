import secrets
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


def generate_invite_code():
    # Generates a random 8-character uppercase hex string (e.g., 'A3F812B4')
    return secrets.token_hex(4).upper()


class Group(models.Model):
    group_name = models.CharField(max_length=50)
    admin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_groups')
    invite_code = models.CharField(
        max_length=8,
        unique=True,
        default=generate_invite_code
    )
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.group_name


class GroupMembership(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='memberships')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'group')  # Prevents duplicate memberships


class GroupInvitation(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='invitations')
    invited_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='invitations')
    accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('group', 'invited_user')  # Prevents duplicate pending invites


class Task(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='tasks')
    task = models.CharField(max_length=255)
    deadline = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.task


class TaskCompletion(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='completions')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='completions')
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'task')  # Prevents duplicate task completions