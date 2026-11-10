from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_group, name='create_group'),
    path('join/', views.join_group, name='join_group'),
    path('invitation/accept/<int:invitation_id>/', views.accept_invitation, name='accept_invitation'),
    path('invitation/decline/<int:invitation_id>/', views.decline_invitation, name='decline_invitation'),
    path('task/create/<int:group_id>/', views.create_task, name='create_task'),
    path('task/toggle/<int:task_id>/', views.toggle_task, name='toggle_task'),
]