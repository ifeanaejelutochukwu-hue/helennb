from django.contrib import admin
from .models import StaffProfile, Department, Qualification, LeaveRequest


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'head']


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ['staff_id', 'get_full_name', 'role', 'department', 'status', 'date_of_employment']
    list_filter = ['role', 'department', 'status']
    search_fields = ['first_name', 'last_name', 'staff_id']
    readonly_fields = ['staff_id']


@admin.register(Qualification)
class QualificationAdmin(admin.ModelAdmin):
    list_display = ['staff', 'degree', 'institution', 'year_obtained']


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ['staff', 'leave_type', 'start_date', 'end_date', 'status']
    list_filter = ['status', 'leave_type']
