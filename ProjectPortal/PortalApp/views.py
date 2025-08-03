from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login, authenticate
from django.contrib.auth.forms import AuthenticationForm
import datetime

from .forms import ProjectForm, ReviewForm, StudentRegistrationForm
from .models import Project


# ✅ Home Page
def home(request):
    return render(request, 'home.html')


# ✅ Custom login view that verifies role toggle (Admin/User)

def custom_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        role = request.POST.get('role', 'user')  # get role from hidden field (toggle)

        if form.is_valid():
            user = form.get_user()

            # 🔒 Validate selected role with actual user role
            if (role == 'admin' and user.is_staff) or (role == 'user' and not user.is_staff):
                auth_login(request, user)
                return redirect('after_login_redirect')
            else:
                messages.error(request, "You're not authorized for this role.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


# ✅ Registration for both Admin and User with redirect fix
@login_required
def student_register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            # ✅ Read toggle-based role from form
            role = request.POST.get('role', 'user')
            user.is_staff = True if role == 'admin' else False

 # Ensure password is hashed
            user.save()

            # 🔑 Login user immediately
            auth_login(request, user)

            # 🔄 Redirect based on role
            return redirect('after_login_redirect')
    else:
        form = StudentRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


# ✅ Redirect after login based on role

def after_login_redirect(request):
    if request.user.is_staff:
        return redirect('admin_view')
    else:
        return redirect('dashboard')


# ✅ Student Dashboard
@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_view')  # Optional: Extra protection
    projects = Project.objects.filter(student=request.user)
    return render(request, 'dashboard.html', {'projects': projects})


# ✅ Admin Dashboard (view all submissions)
@login_required
def admin_view(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    projects = Project.objects.all()
    return render(request, 'admin_view.html', {'projects': projects})


# ✅ Submit Project — Block admin from this route
@login_required
def submit_project(request):
    # ❌ If admin tries to access this, redirect or show message
    if request.user.is_staff:
        return render(request, 'submit_project.html', {
            'error': "You're not authorized for this role.",
            'form': None
        })

    # ✅ For normal user, allow form submission
    form = ProjectForm(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False)
        project.student = request.user
        project.save()
        messages.success(request, 'Project submitted successfully!')
        return redirect('dashboard')

    return render(request, 'submit_project.html', {'form': form})


# ✅ Admin Review Project
@login_required
def review_project(request, project_id):
    if not request.user.is_staff:
        return redirect('dashboard')

    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            send_mail(
                subject='Project Review Update',
                message=f'Your project "{project.title}" has been {project.status}. Feedback: {project.feedback}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[project.student.email],
                fail_silently=True,
            )
            return redirect('admin_view')
    else:
        form = ReviewForm(instance=project)

    return render(request, 'review.html', {'form': form, 'project': project})
