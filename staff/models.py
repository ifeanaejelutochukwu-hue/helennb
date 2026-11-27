"""
Staff Models - StaffProfile, Qualification, LeaveRequest
"""

from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    head = models.ForeignKey(
        'StaffProfile', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='department_head_of'
    )
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class StaffProfile(models.Model):
    MALE = 'M'
    FEMALE = 'F'
    GENDER_CHOICES = [(MALE, 'Male'), (FEMALE, 'Female')]

    ROLE_CHOICES = [
        ('principal', 'Principal'),
        ('vice_principal', 'Vice Principal'),
        ('head_teacher', 'Head Teacher'),
        ('teacher', 'Teacher'),
        ('admin_officer', 'Admin Officer'),
        ('accountant', 'Accountant'),
        ('librarian', 'Librarian'),
        ('counselor', 'Counselor'),
        ('support', 'Support Staff'),
    ]

    STATUS_ACTIVE = 'active'
    STATUS_ON_LEAVE = 'on_leave'
    STATUS_RESIGNED = 'resigned'
    STATUS_TERMINATED = 'terminated'

    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_ON_LEAVE, 'On Leave'),
        (STATUS_RESIGNED, 'Resigned'),
        (STATUS_TERMINATED, 'Terminated'),
    ]

    user = models.OneToOneField(
        'accounts.User', on_delete=models.CASCADE, related_name='staff_profile'
    )
    staff_id = models.CharField(max_length=20, unique=True, editable=False)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    photo = models.ImageField(upload_to='staff/', blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='teacher')
    date_of_employment = models.DateField()
    salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    def get_full_name(self):
        parts = [self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        parts.append(self.last_name)
        return ' '.join(parts)

    def save(self, *args, **kwargs):
        if not self.staff_id:
            import datetime
            year = datetime.date.today().year
            count = StaffProfile.objects.count() + 1
            self.staff_id = f"HBS-STAFF-{year}-{count:03d}"
        super().save(*args, **kwargs)


class Qualification(models.Model):
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, related_name='qualifications')
    degree = models.CharField(max_length=100)  # e.g. B.Ed, M.Sc
    institution = models.CharField(max_length=200)
    year_obtained = models.PositiveIntegerField()
    certificate = models.FileField(upload_to='certificates/', blank=True, null=True)

    def __str__(self):
        return f"{self.staff} - {self.degree} ({self.year_obtained})"


class LeaveRequest(models.Model):
    LEAVE_ANNUAL = 'annual'
    LEAVE_SICK = 'sick'
    LEAVE_MATERNITY = 'maternity'
    LEAVE_PATERNITY = 'paternity'
    LEAVE_EMERGENCY = 'emergency'
    LEAVE_UNPAID = 'unpaid'

    LEAVE_TYPES = [
        (LEAVE_ANNUAL, 'Annual Leave'),
        (LEAVE_SICK, 'Sick Leave'),
        (LEAVE_MATERNITY, 'Maternity Leave'),
        (LEAVE_PATERNITY, 'Paternity Leave'),
        (LEAVE_EMERGENCY, 'Emergency Leave'),
        (LEAVE_UNPAID, 'Unpaid Leave'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    reviewed_by = models.ForeignKey(
        StaffProfile, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='leave_reviews'
    )
    review_comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.staff} - {self.get_leave_type_display()} ({self.start_date} to {self.end_date})"

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1
