from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import AlumniProfile, JobPosting, Event, Discussion, JobApplication, StudentProfile

ROLE_CHOICES = (
    ('alumni', 'Alumni'),
    ('student', 'Student'),
)

class SimpleRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True)

    class Meta:
        model = User
        fields = ("username", "email", "role", "password1", "password2")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.help_text = None


class ProfileForm(forms.ModelForm):
    class Meta:
        model = AlumniProfile
        fields = [
            'avatar','phone','graduation_year','branch','bio',
            'linkedin','github','skills','achievements','location',
            'resume','mentoring_available','job_interests','status','is_donor'
        ]


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['branch', 'year', 'roll_number']


class JobForm(forms.ModelForm):
    class Meta:
        model = JobPosting
        fields = ['title','company','description','location','experience_required','apply_link','active']


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['resume','cover_letter']


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title','description','date','location','banner']


class DiscussionForm(forms.ModelForm):
    class Meta:
        model = Discussion
        fields = ['message']
