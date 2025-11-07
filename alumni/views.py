from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models import Q

from .models import AlumniProfile, StudentProfile, JobPosting, JobApplication, Event, Discussion, MentorshipRequest
from .forms import SimpleRegisterForm, ProfileForm, StudentProfileForm, JobForm, JobApplicationForm, EventForm, DiscussionForm


class RoleRedirectLoginView(LoginView):
    template_name = 'shared/login.html'
    def get_success_url(self):
        user = self.request.user
        if hasattr(user, 'alumni_profile'):
            return reverse('alumni:alumni_dashboard')
        if hasattr(user, 'student_profile'):
            return reverse('alumni:student_dashboard')
        return reverse('alumni:home')


def home(request):
    """
    Public home view: if not logged in shows login/register CTA;
    if logged in, redirect to role-based dashboard.
    """
    if not request.user.is_authenticated:
        return render(request, 'shared/home_public.html')
    if hasattr(request.user, 'alumni_profile'):
        return redirect('alumni:alumni_dashboard')
    return redirect('alumni:student_dashboard')



def register(request):
    if request.method == 'POST':
        form = SimpleRegisterForm(request.POST)
        profile_form = ProfileForm(request.POST, request.FILES)
        student_form = StudentProfileForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get('email')
            user.save()
            role = form.cleaned_data.get('role')
            if role == 'alumni':
                if profile_form.is_valid():
                    ap = profile_form.save(commit=False)
                    ap.user = user
                    ap.save()
                else:
                    AlumniProfile.objects.create(user=user)
            else:
                if student_form.is_valid():
                    sp = student_form.save(commit=False)
                    sp.user = user
                    sp.save()
                else:
                    StudentProfile.objects.create(user=user)
            messages.success(request, 'Account created. Please login.')
            return redirect('alumni:login')
    else:
        form = SimpleRegisterForm()
        profile_form = ProfileForm()
        student_form = StudentProfileForm()
    return render(request, 'shared/register.html', {
        'form': form, 'profile_form': profile_form, 'student_form': student_form
    })


@login_required
def alumni_dashboard(request):
    # only alumni
    if not hasattr(request.user, 'alumni_profile'):
        return redirect('alumni:student_dashboard')

    jobs_posted_count = JobPosting.objects.filter(employer=request.user).count()
    mentorship_requests_count = MentorshipRequest.objects.filter(mentor=request.user).count()
    events_count = Event.objects.count()

    recent_jobs = JobPosting.objects.filter(employer=request.user).order_by('-created_at')[:5]
    recent_requests = MentorshipRequest.objects.filter(mentor=request.user).order_by('-created_at')[:5]
    recent_events = Event.objects.order_by('date')[:5]

    context = {
        'jobs_posted_count': jobs_posted_count,
        'mentorship_requests_count': mentorship_requests_count,
        'events_count': events_count,
        'recent_jobs': recent_jobs,
        'recent_requests': recent_requests,
        'recent_events': recent_events,
    }
    return render(request, 'dashboards/alumni_dashboard.html', context)


@login_required
def student_dashboard(request):
    if not hasattr(request.user, 'student_profile'):
        return redirect('alumni:alumni_dashboard')

    jobs_applied_count = JobApplication.objects.filter(user=request.user).count()
    mentors_contacted_count = MentorshipRequest.objects.filter(mentee=request.user).count()
    recent_jobs = JobPosting.objects.filter(active=True).order_by('-created_at')[:6]
    available_mentors = AlumniProfile.objects.filter(mentoring_available=True).exclude(user=request.user).order_by('user__username')[:6]

    sent_requests = MentorshipRequest.objects.filter(mentee=request.user)
    sent_requests_dict = {req.mentor_id: req for req in sent_requests}  # same as before

    context = {
        'jobs_applied_count': jobs_applied_count,
        'mentors_contacted_count': mentors_contacted_count,
        'recent_jobs': recent_jobs,
        'available_mentors': available_mentors,
        'sent_requests_dict': sent_requests_dict,
    }
    return render(request, 'dashboards/student_dashboard.html', context)




@login_required
def profile_detail(request, pk):
    user = get_object_or_404(User, pk=pk)
    return render(request, 'shared/profile_detail.html', {
        'profile': getattr(user, 'alumni_profile', None),
        'student_profile': getattr(user, 'student_profile', None)})


@login_required
def edit_profile(request):
    if hasattr(request.user, 'alumni_profile'):
        profile = request.user.alumni_profile
        form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    else:
        profile = getattr(request.user, 'student_profile', None)
        form = StudentProfileForm(request.POST or None, instance=profile)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect('alumni:profile_detail', pk=request.user.pk)
    return render(request, 'shared/profile_edit.html', {'form': form})


@login_required
def job_list(request):
    q = request.GET.get('q', '')
    jobs = JobPosting.objects.filter(active=True)
    if q:
        jobs = jobs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(company__icontains=q))
    return render(request, 'jobs/job_list.html', {'jobs': jobs, 'q': q})


@login_required
def job_detail(request, pk):
    job = get_object_or_404(JobPosting, pk=pk)
    already_applied = JobApplication.objects.filter(job=job, user=request.user).exists()
    apply_form = JobApplicationForm()
    return render(request, 'jobs/job_detail.html', {'job': job, 'already_applied': already_applied, 'apply_form': apply_form})


@login_required
def job_create(request):
    # Only alumni may create jobs (Option A)
    if not hasattr(request.user, 'alumni_profile'):
        messages.error(request, "Only alumni can post jobs.")
        return redirect('alumni:job_list')

    form = JobForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        job = form.save(commit=False)
        job.employer = request.user
        job.save()
        messages.success(request, "Job posted.")
        return redirect('alumni:job_list')
    return render(request, 'jobs/job_form.html', {'form': form})


@login_required
def apply_job(request, pk):
    job = get_object_or_404(JobPosting, pk=pk)
    # both students and alumni can apply
    if JobApplication.objects.filter(job=job, user=request.user).exists():
        messages.error(request, "You already applied for this job.")
        return redirect('alumni:job_detail', pk=pk)
    form = JobApplicationForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        app = form.save(commit=False)
        app.job = job
        app.user = request.user
        app.save()
        messages.success(request, "Applied successfully.")
        return redirect('alumni:job_detail', pk=pk)
    return redirect('alumni:job_detail', pk=pk)


@login_required
def event_list(request):
    if hasattr(request.user, 'student_profile'):
        messages.error(request, "Events are viewable by alumni only.")
        return redirect('alumni:student_dashboard')
    events = Event.objects.order_by('-date')
    return render(request, 'alumni/event_list.html', {'events': events})


@login_required
def event_detail(request, pk):
    if hasattr(request.user, 'student_profile'):
        messages.error(request, "Events are viewable by alumni only.")
        return redirect('alumni:student_dashboard')
    ev = get_object_or_404(Event, pk=pk)
    discussions = ev.discussions.order_by('created_at')
    form = None
    if hasattr(request.user, 'alumni_profile'):
        form = DiscussionForm(request.POST or None)
        if request.method == 'POST' and form.is_valid():
            d = form.save(commit=False)
            d.event = ev
            d.user = request.user
            d.save()
            return redirect('alumni:event_detail', pk=pk)
    return render(request, 'alumni/event_detail.html', {'event': ev, 'discussions': discussions, 'form': form})


@login_required
def find_mentors(request):
    # students view available mentors
    if hasattr(request.user, 'alumni_profile'):
        return redirect('alumni:mentor_requests')
    mentors = AlumniProfile.objects.filter(mentoring_available=True).exclude(user=request.user)
    branch = request.GET.get('branch', '')
    if branch:
        mentors = mentors.filter(branch__icontains=branch)
    return render(request, 'student/mentor_list.html', {'mentors': mentors, 'branch': branch})


@login_required
def request_mentorship(request, mentor_id):
    # only students send requests
    if hasattr(request.user, 'alumni_profile'):
        messages.error(request, "Alumni cannot request mentorship.")
        return redirect('alumni:mentor_requests')
    mentor_user = get_object_or_404(User, pk=mentor_id)
    if not hasattr(mentor_user, 'alumni_profile') or not mentor_user.alumni_profile.mentoring_available:
        messages.error(request, "This user is not available for mentorship.")
        return redirect('alumni:find_mentors')
    if request.method == 'POST':
        msg = request.POST.get('message', '')
        MentorshipRequest.objects.create(mentee=request.user, mentor=mentor_user, message=msg)
        messages.success(request, "Mentorship request sent.")
        return redirect('alumni:find_mentors')
    return render(request, 'student/request_mentorship.html', {'mentor': mentor_user})

@login_required
def my_mentorship_requests(request):
    if not hasattr(request.user, 'student_profile'):
        messages.error(request, "Only students can view their mentorship requests.")
        return redirect('alumni:alumni_dashboard')
    
    requests_sent = MentorshipRequest.objects.filter(mentee=request.user).order_by('-created_at')
    
    return render(request, 'student/my_requests.html', {'requests': requests_sent})

@login_required
def mentor_requests(request):
    if not hasattr(request.user, 'alumni_profile'):
        messages.error(request, "Only alumni can view mentorship requests.")
        return redirect('alumni:find_mentors')
    if not request.user.alumni_profile.mentoring_available:
        messages.error(request, "You have not enabled mentorship availability.")
        return redirect('alumni:alumni_dashboard')

    if request.method == 'POST':
        req_id = request.POST.get('request_id')
        action = request.POST.get('action')
        mentorship_request = get_object_or_404(MentorshipRequest, pk=req_id, mentor=request.user)
        
        if action == 'accept':
            mentorship_request.status = 'accepted'
            messages.success(request, f"Mentorship request from {mentorship_request.mentee.get_full_name()} accepted.")
        elif action == 'reject':
            mentorship_request.status = 'rejected'
            messages.success(request, f"Mentorship request from {mentorship_request.mentee.get_full_name()} rejected.")
        mentorship_request.save()
        return redirect('alumni:mentor_requests')

    reqs = MentorshipRequest.objects.filter(mentor=request.user).order_by('-created_at')
    return render(request, 'alumni/mentor_requests.html', {'requests': reqs})
