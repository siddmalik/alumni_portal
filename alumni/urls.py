from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

app_name = 'alumni'

urlpatterns = [
    path('', views.home, name='home'),

    # dashboards
    path('dashboard/alumni/', views.alumni_dashboard, name='alumni_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),

    # auth: uses RoleRedirectLoginView
    path('login/', views.RoleRedirectLoginView.as_view(next_page='alumni:home'), name='login'),
   path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),

    # profile
    path('profile/<int:pk>/', views.profile_detail, name='profile_detail'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # jobs
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/create/', views.job_create, name='job_create'),
    path('jobs/<int:pk>/', views.job_detail, name='job_detail'),
    path('jobs/<int:pk>/apply/', views.apply_job, name='apply_job'),

    # events
    path('events/', views.event_list, name='event_list'),
    path('events/<int:pk>/', views.event_detail, name='event_detail'),

    # mentorship
    path('mentors/', views.find_mentors, name='find_mentors'),
    path('mentors/request/<int:mentor_id>/', views.request_mentorship, name='request_mentorship'),
    path('mentors/requests/', views.mentor_requests, name='mentor_requests'),
    path('my-mentorship-requests/', views.my_mentorship_requests, name='my_mentorship_requests'),
]
