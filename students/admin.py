from django.contrib import admin
from .models import StudentProfile, ParentGuardian, Enrollment, Attendance


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['admission_number', 'get_full_name', 'current_class', 'status', 'admission_date']
    list_filter = ['status', 'current_class', 'gender']
    search_fields = ['first_name', 'last_name', 'admission_number']
    readonly_fields = ['student_id']


@admin.register(ParentGuardian)
class ParentGuardianAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'relationship', 'phone', 'email']
    search_fields = ['first_name', 'last_name', 'phone']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'class_level', 'academic_year', 'term', 'is_active']
    list_filter = ['academic_year', 'term', 'class_level']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'status', 'term']
    list_filter = ['status', 'date', 'term']
    search_fields = ['student__first_name', 'student__last_name']
