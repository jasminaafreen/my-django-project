from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # ✅ Custom login and registration with toggle
    path('login/', views.custom_login, name='login'),
    path('register/', views.student_register, name='student_register'),

    # ✅ Role-based redirection after login
    path('after-login/', views.after_login_redirect, name='after_login_redirect'),

    # ✅ Functional Views
    path('dashboard/', views.dashboard, name='dashboard'),
    path('submit/', views.submit_project, name='submit_project'),
    path('admin-view/', views.admin_view, name='admin_view'),
    path('review/<int:project_id>/', views.review_project, name='review_project'),
]
