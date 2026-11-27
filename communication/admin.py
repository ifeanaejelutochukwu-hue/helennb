from django.contrib import admin
from .models import Announcement, SchoolEvent, CircularLetter


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'audience', 'priority', 'is_published', 'publish_date']
    list_filter = ['audience', 'priority', 'is_published']


@admin.register(SchoolEvent)
class SchoolEventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_type', 'start_date', 'end_date', 'venue']
    list_filter = ['event_type']


@admin.register(CircularLetter)
class CircularLetterAdmin(admin.ModelAdmin):
    list_display = ['reference_number', 'subject', 'date_issued']
    search_fields = ['reference_number', 'subject']
