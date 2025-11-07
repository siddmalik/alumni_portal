from django.db import models
from django.contrib.auth.models import User
import uuid

def resume_upload_path(instance, filename):
    return f"resumes/user_{instance.user.id}/{filename}"

class AlumniProfile(models.Model):
    STATUS_CHOICES = [
        ('working', 'Working'),
        ('studying', 'Studying'),
        ('founder', 'Startup Founder'),
        ('other', 'Other'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='alumni_profile')
    verified = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, blank=True)
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    branch = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    skills = models.CharField(max_length=500, blank=True)
    achievements = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    resume = models.FileField(upload_to=resume_upload_path, blank=True, null=True)
    mentoring_available = models.BooleanField(default=False)
    job_interests = models.CharField(max_length=300, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='working')
    is_donor = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    branch = models.CharField(max_length=100, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    roll_number = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"


class VerificationToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)


class JobPosting(models.Model):
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_postings')
    title = models.CharField(max_length=250)
    company = models.CharField(max_length=250, blank=True)
    description = models.TextField()
    location = models.CharField(max_length=250, blank=True)
    experience_required = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    apply_link = models.URLField(blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} @ {self.company or self.employer.get_full_name()}"


class JobApplication(models.Model):
    job = models.ForeignKey(JobPosting, on_delete=models.CASCADE, related_name='applications')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_applications')
    resume = models.FileField(upload_to='applications/', blank=True, null=True)
    cover_letter = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job', 'user')

    def __str__(self):
        return f"{self.user.username} -> {self.job.title}"


class MentorshipRequest(models.Model):
    mentee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mentee_requests')
    mentor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mentor_requests')
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"{self.mentee.username} -> {self.mentor.username} ({self.status})"


class Event(models.Model):
    title = models.CharField(max_length=250)
    description = models.TextField()
    date = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    location = models.CharField(max_length=250, blank=True)
    banner = models.ImageField(upload_to='event_banners/', blank=True, null=True)

    def __str__(self):
        return self.title


class Discussion(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='discussions')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
