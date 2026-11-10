from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='default'),
    path('login/', views.login_view, name='login'),
]