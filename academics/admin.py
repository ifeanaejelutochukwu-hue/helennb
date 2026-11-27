from django.contrib import admin
from .models import AcademicYear, Term, ClassLevel, Subject, TeacherSubjectAssignment, Timetable, Assignment, Grade


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_date', 'end_date', 'is_current']


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ['name', 'academic_year', 'start_date', 'end_date', 'is_current']
    list_filter = ['academic_year', 'name']


@admin.register(ClassLevel)
class ClassLevelAdmin(admin.ModelAdmin):
    list_display = ['name', 'section', 'order', 'class_teacher']
    list_filter = ['section']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active']
    filter_horizontal = ['class_levels']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'term', 'ca1', 'ca2', 'exam', 'total', 'grade_letter']
    list_filter = ['term', 'subject', 'class_level']
    search_fields = ['student__first_name', 'student__last_name']

    @admin.display(description='Total')
    def total(self, obj):
        return obj.total

    @admin.display(description='Grade')
    def grade_letter(self, obj):
        return obj.grade_letter


admin.site.register(TeacherSubjectAssignment)
admin.site.register(Timetable)
admin.site.register(Assignment)
