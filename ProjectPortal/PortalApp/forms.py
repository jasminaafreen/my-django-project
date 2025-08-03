from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Project

# ✅ Form for submitting a project
class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'abstract', 'technology_used', 'file']

# ✅ Form for admin to review a project
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['status', 'feedback']

# ✅ Form for registering both students and admins
class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    # ✅ Optional: Save email and other data cleanly
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
