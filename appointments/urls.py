from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='appointments/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('barber-dashboard/', views.barber_dashboard, name='barber_dashboard'),
    path('book/', views.book_appointment, name='book_appointment'),
    path('success/<int:appointment_id>/', views.appointment_success, name='appointment_success'),
    path('appointments/', views.appointments_list, name='appointments_list'),
    path('appointments/<int:appointment_id>/update-status/', views.update_appointment_status, name='update_appointment_status'),
]