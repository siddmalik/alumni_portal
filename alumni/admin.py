from django.contrib import admin
from .models import (
AlumniProfile, VerificationToken,JobPosting, MentorshipRequest, Event, Discussion,
)


@admin.register(AlumniProfile)
class AlumniProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'verified', 'graduation_year', 'branch')


admin.site.register(VerificationToken)
admin.site.register(Event)


