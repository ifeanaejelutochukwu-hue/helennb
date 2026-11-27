"""
Communication Models - Announcement, Notice, Message, Event
"""

from django.db import models


class Announcement(models.Model):
    PRIORITY_LOW = 'low'
    PRIORITY_NORMAL = 'normal'
    PRIORITY_HIGH = 'high'
    PRIORITY_URGENT = 'urgent'

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_NORMAL, 'Normal'),
        (PRIORITY_HIGH, 'High'),
        (PRIORITY_URGENT, 'Urgent'),
    ]

    AUDIENCE_ALL = 'all'
    AUDIENCE_STAFF = 'staff'
    AUDIENCE_STUDENTS = 'students'
    AUDIENCE_PARENTS = 'parents'
    AUDIENCE_NURSERY = 'nursery'
    AUDIENCE_PRIMARY = 'primary'
    AUDIENCE_SECONDARY = 'secondary'

    AUDIENCE_CHOICES = [
        (AUDIENCE_ALL, 'Everyone'),
        (AUDIENCE_STAFF, 'Staff Only'),
        (AUDIENCE_STUDENTS, 'Students Only'),
        (AUDIENCE_PARENTS, 'Parents Only'),
        (AUDIENCE_NURSERY, 'Nursery Section'),
        (AUDIENCE_PRIMARY, 'Primary Section'),
        (AUDIENCE_SECONDARY, 'Secondary Section'),
    ]

    title = models.CharField(max_length=200)
    content = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default=AUDIENCE_ALL)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_NORMAL)
    published_by = models.ForeignKey('staff.StaffProfile', on_delete=models.SET_NULL, null=True, blank=True)
    attachment = models.FileField(upload_to='announcements/', blank=True, null=True)
    is_published = models.BooleanField(default=True)
    publish_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_audience_display()})"


class SchoolEvent(models.Model):
    EVENT_TYPES = [
        ('academic', 'Academic'),
        ('sports', 'Sports'),
        ('cultural', 'Cultural'),
        ('exam', 'Examination'),
        ('holiday', 'Holiday'),
        ('pta', 'PTA Meeting'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default='academic')
    description = models.TextField(blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    venue = models.CharField(max_length=200, blank=True)
    is_public = models.BooleanField(default=True)
    organized_by = models.ForeignKey('staff.StaffProfile', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_date']

    def __str__(self):
        return f"{self.title} | {self.start_date.strftime('%d %b %Y')}"


class CircularLetter(models.Model):
    reference_number = models.CharField(max_length=50, unique=True)
    subject = models.CharField(max_length=200)
    body = models.TextField()
    attachment = models.FileField(upload_to='circulars/', blank=True, null=True)
    issued_by = models.ForeignKey('staff.StaffProfile', on_delete=models.SET_NULL, null=True, blank=True)
    date_issued = models.DateField(auto_now_add=True)
    target_classes = models.ManyToManyField('academics.ClassLevel', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_issued']

    def __str__(self):
        return f"[{self.reference_number}] {self.subject}"
