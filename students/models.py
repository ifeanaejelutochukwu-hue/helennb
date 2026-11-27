"""
Students Models - StudentProfile, Enrollment, Attendance
"""

from django.db import models
from django.core.validators import RegexValidator


class StudentProfile(models.Model):
    MALE = 'M'
    FEMALE = 'F'
    GENDER_CHOICES = [(MALE, 'Male'), (FEMALE, 'Female')]

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-'),
    ]

    RELIGION_CHOICES = [
        ('christianity', 'Christianity'),
        ('islam', 'Islam'),
        ('other', 'Other'),
    ]

    STATUS_ACTIVE = 'active'
    STATUS_GRADUATED = 'graduated'
    STATUS_TRANSFERRED = 'transferred'
    STATUS_WITHDRAWN = 'withdrawn'

    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_GRADUATED, 'Graduated'),
        (STATUS_TRANSFERRED, 'Transferred'),
        (STATUS_WITHDRAWN, 'Withdrawn'),
    ]

    user = models.OneToOneField(
        'accounts.User', on_delete=models.CASCADE,
        related_name='student_profile', null=True, blank=True
    )
    student_id = models.CharField(max_length=20, unique=True, editable=False)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True)
    religion = models.CharField(max_length=20, choices=RELIGION_CHOICES, blank=True)
    nationality = models.CharField(max_length=50, default='Nigerian')
    state_of_origin = models.CharField(max_length=50, blank=True)
    lga = models.CharField(max_length=50, blank=True, verbose_name='LGA')
    address = models.TextField()
    photo = models.ImageField(upload_to='students/', blank=True, null=True)
    current_class = models.ForeignKey(
        'academics.ClassLevel', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    admission_date = models.DateField()
    admission_number = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.get_full_name()} ({self.admission_number})"

    def get_full_name(self):
        parts = [self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        parts.append(self.last_name)
        return ' '.join(parts)

    def save(self, *args, **kwargs):
        if not self.student_id:
            import datetime
            year = datetime.date.today().year
            count = StudentProfile.objects.filter(
                admission_date__year=year
            ).count() + 1
            self.student_id = f"HBS{year}{count:04d}"
        super().save(*args, **kwargs)

    @property
    def age(self):
        import datetime
        today = datetime.date.today()
        born = self.date_of_birth
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


class ParentGuardian(models.Model):
    RELATIONSHIP_CHOICES = [
        ('father', 'Father'), ('mother', 'Mother'),
        ('guardian', 'Guardian'), ('other', 'Other'),
    ]

    user = models.OneToOneField(
        'accounts.User', on_delete=models.CASCADE,
        related_name='parent_profile', null=True, blank=True
    )
    students = models.ManyToManyField(StudentProfile, related_name='parents', blank=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    is_emergency_contact = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.get_relationship_display()})"


class Enrollment(models.Model):
    """Tracks which class a student was in during each academic year/term."""
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    class_level = models.ForeignKey('academics.ClassLevel', on_delete=models.CASCADE)
    academic_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    term = models.ForeignKey('academics.Term', on_delete=models.CASCADE)
    enrolled_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['student', 'academic_year', 'term']
        ordering = ['-enrolled_date']

    def __str__(self):
        return f"{self.student} - {self.class_level} - {self.term}"


class Attendance(models.Model):
    STATUS_PRESENT = 'present'
    STATUS_ABSENT = 'absent'
    STATUS_LATE = 'late'
    STATUS_EXCUSED = 'excused'

    STATUS_CHOICES = [
        (STATUS_PRESENT, 'Present'),
        (STATUS_ABSENT, 'Absent'),
        (STATUS_LATE, 'Late'),
        (STATUS_EXCUSED, 'Excused'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PRESENT)
    term = models.ForeignKey('academics.Term', on_delete=models.CASCADE)
    marked_by = models.ForeignKey(
        'staff.StaffProfile', on_delete=models.SET_NULL,
        null=True, blank=True
    )
    remark = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.student} | {self.date} | {self.get_status_display()}"
