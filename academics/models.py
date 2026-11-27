"""
Academics Models - AcademicYear, Term, ClassLevel, Subject, Timetable, Assignment, Grade
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class AcademicYear(models.Model):
    name = models.CharField(max_length=20, unique=True)  # e.g. 2024/2025
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.is_current:
            AcademicYear.objects.exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)

    @classmethod
    def get_current(cls):
        return cls.objects.filter(is_current=True).first()


class Term(models.Model):
    FIRST = '1st'
    SECOND = '2nd'
    THIRD = '3rd'
    TERM_CHOICES = [(FIRST, 'First Term'), (SECOND, 'Second Term'), (THIRD, 'Third Term')]

    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='terms')
    name = models.CharField(max_length=5, choices=TERM_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        unique_together = ['academic_year', 'name']
        ordering = ['academic_year', 'name']

    def __str__(self):
        return f"{self.get_name_display()} - {self.academic_year}"

    def save(self, *args, **kwargs):
        if self.is_current:
            Term.objects.exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)

    @classmethod
    def get_current(cls):
        return cls.objects.filter(is_current=True).first()


class ClassLevel(models.Model):
    NURSERY = 'nursery'
    PRIMARY = 'primary'
    SECONDARY = 'secondary'

    SECTION_CHOICES = [
        (NURSERY, 'Nursery'),
        (PRIMARY, 'Primary'),
        (SECONDARY, 'Secondary'),
    ]

    name = models.CharField(max_length=50)  # e.g. "JSS 1", "Primary 3", "Nursery 2"
    section = models.CharField(max_length=20, choices=SECTION_CHOICES)
    order = models.PositiveIntegerField(default=0, help_text='Used for sorting levels')
    class_teacher = models.ForeignKey(
        'staff.StaffProfile', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='class_teacher_of'
    )

    class Meta:
        ordering = ['section', 'order', 'name']
        unique_together = ['name', 'section']

    def __str__(self):
        return f"{self.name} ({self.get_section_display()})"


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    class_levels = models.ManyToManyField(ClassLevel, related_name='subjects', blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class TeacherSubjectAssignment(models.Model):
    """Maps a teacher to a subject and class level for a given term."""
    teacher = models.ForeignKey('staff.StaffProfile', on_delete=models.CASCADE, related_name='subject_assignments')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)

    class Meta:
        unique_together = ['teacher', 'subject', 'class_level', 'term']

    def __str__(self):
        return f"{self.teacher} - {self.subject} - {self.class_level}"


class Timetable(models.Model):
    MONDAY = 'MON'
    TUESDAY = 'TUE'
    WEDNESDAY = 'WED'
    THURSDAY = 'THU'
    FRIDAY = 'FRI'

    DAY_CHOICES = [
        (MONDAY, 'Monday'), (TUESDAY, 'Tuesday'), (WEDNESDAY, 'Wednesday'),
        (THURSDAY, 'Thursday'), (FRIDAY, 'Friday'),
    ]

    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE, related_name='timetable')
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey('staff.StaffProfile', on_delete=models.SET_NULL, null=True, blank=True)
    day = models.CharField(max_length=3, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ['day', 'start_time']

    def __str__(self):
        return f"{self.class_level} | {self.get_day_display()} {self.start_time}-{self.end_time} | {self.subject}"


class Assignment(models.Model):
    STATUS_OPEN = 'open'
    STATUS_CLOSED = 'closed'
    STATUS_GRADED = 'graded'

    STATUS_CHOICES = [
        (STATUS_OPEN, 'Open'), (STATUS_CLOSED, 'Closed'), (STATUS_GRADED, 'Graded'),
    ]

    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    teacher = models.ForeignKey('staff.StaffProfile', on_delete=models.CASCADE)
    description = models.TextField()
    due_date = models.DateField()
    max_score = models.PositiveIntegerField(default=100)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_OPEN)
    attachment = models.FileField(upload_to='assignments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.class_level} - {self.subject}"


class Grade(models.Model):
    """Stores individual student scores for a subject per term."""
    student = models.ForeignKey('students.StudentProfile', on_delete=models.CASCADE, related_name='grades')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE)

    # Score breakdown
    ca1 = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                               validators=[MinValueValidator(0), MaxValueValidator(20)],
                               verbose_name='1st CA (20)')
    ca2 = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                               validators=[MinValueValidator(0), MaxValueValidator(20)],
                               verbose_name='2nd CA (20)')
    exam = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                validators=[MinValueValidator(0), MaxValueValidator(60)],
                                verbose_name='Exam (60)')

    teacher = models.ForeignKey('staff.StaffProfile', on_delete=models.SET_NULL, null=True, blank=True)
    remarks = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'subject', 'term']
        ordering = ['student', 'subject']

    def __str__(self):
        return f"{self.student} | {self.subject} | {self.term} | Total: {self.total}"

    @property
    def total(self):
        return self.ca1 + self.ca2 + self.exam

    @property
    def grade_letter(self):
        total = float(self.total)
        if total >= 75:
            return 'A'
        elif total >= 65:
            return 'B'
        elif total >= 55:
            return 'C'
        elif total >= 45:
            return 'D'
        elif total >= 40:
            return 'E'
        else:
            return 'F'

    @property
    def grade_remark(self):
        return {
            'A': 'Excellent', 'B': 'Very Good', 'C': 'Good',
            'D': 'Pass', 'E': 'Fair', 'F': 'Fail'
        }.get(self.grade_letter, '')
