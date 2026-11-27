"""
Accounts Models - Custom User with role-based access control
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Extended user model with role-based access."""

    ROLE_ADMIN = 'admin'
    ROLE_TEACHER = 'teacher'
    ROLE_STUDENT = 'student'
    ROLE_PARENT = 'parent'
    ROLE_ACCOUNTANT = 'accountant'
    ROLE_LIBRARIAN = 'librarian'

    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Administrator'),
        (ROLE_TEACHER, 'Teacher'),
        (ROLE_STUDENT, 'Student'),
        (ROLE_PARENT, 'Parent / Guardian'),
        (ROLE_ACCOUNTANT, 'Accountant'),
        (ROLE_LIBRARIAN, 'Librarian'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)
    phone = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.ROLE_ADMIN or self.is_superuser

    @property
    def is_teacher(self):
        return self.role == self.ROLE_TEACHER

    @property
    def is_student(self):
        return self.role == self.ROLE_STUDENT

    @property
    def is_parent(self):
        return self.role == self.ROLE_PARENT

    @property
    def is_accountant(self):
        return self.role == self.ROLE_ACCOUNTANT

    def get_dashboard_url(self):
        from django.urls import reverse
        role_urls = {
            self.ROLE_ADMIN: 'dashboard',
            self.ROLE_TEACHER: 'teacher_dashboard',
            self.ROLE_STUDENT: 'student_dashboard',
            self.ROLE_PARENT: 'parent_dashboard',
            self.ROLE_ACCOUNTANT: 'accountant_dashboard',
        }
        return reverse(role_urls.get(self.role, 'dashboard'))
