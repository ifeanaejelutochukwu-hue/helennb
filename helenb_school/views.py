"""
Dashboard views - one per role
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from django.utils import timezone


def landing_page(request):
    """Public landing page — visible to everyone, no login required."""
    from academics.models import AcademicYear, ClassLevel
    from communication.models import Announcement, SchoolEvent
    from students.models import StudentProfile
    from staff.models import StaffProfile

    current_year = AcademicYear.get_current()
    total_students = StudentProfile.objects.filter(status='active').count()
    total_staff = StaffProfile.objects.filter(status='active').count()
    total_classes = ClassLevel.objects.count()
    announcements = Announcement.objects.filter(
        is_published=True, audience__in=['all', 'parents']
    ).order_by('-created_at')[:3]
    upcoming_events = SchoolEvent.objects.filter(
        start_date__gte=timezone.now()
    ).order_by('start_date')[:3]

    # Count by section
    nursery_count = StudentProfile.objects.filter(status='active', current_class__section='nursery').count()
    primary_count = StudentProfile.objects.filter(status='active', current_class__section='primary').count()
    secondary_count = StudentProfile.objects.filter(status='active', current_class__section='secondary').count()

    context = {
        'current_year': current_year,
        'total_students': total_students,
        'total_staff': total_staff,
        'total_classes': total_classes,
        'nursery_count': nursery_count,
        'primary_count': primary_count,
        'secondary_count': secondary_count,
        'announcements': announcements,
        'upcoming_events': upcoming_events,
    }
    return render(request, 'landing.html', context)


@login_required
def dashboard(request):
    user = request.user
    if user.role == 'teacher':
        return teacher_dashboard(request)
    elif user.role == 'student':
        return student_dashboard(request)
    elif user.role == 'parent':
        return parent_dashboard(request)
    elif user.role == 'accountant':
        return accountant_dashboard(request)
    else:
        return admin_dashboard(request)


@login_required
def admin_dashboard(request):
    from students.models import StudentProfile, Attendance
    from staff.models import StaffProfile
    from academics.models import AcademicYear, Term, ClassLevel
    from finance.models import Invoice, Payment
    from communication.models import Announcement

    current_year = AcademicYear.get_current()
    current_term = Term.get_current()
    today = timezone.now().date()

    # Quick stats
    total_students = StudentProfile.objects.filter(status='active').count()
    total_staff = StaffProfile.objects.filter(status='active').count()
    total_classes = ClassLevel.objects.count()

    # Section breakdown
    nursery_count = StudentProfile.objects.filter(status='active', current_class__section='nursery').count()
    primary_count = StudentProfile.objects.filter(status='active', current_class__section='primary').count()
    secondary_count = StudentProfile.objects.filter(status='active', current_class__section='secondary').count()

    # Finance overview
    total_invoiced = Invoice.objects.filter(
        fee_structure__academic_year=current_year
    ).aggregate(total=Sum('amount_due'))['total'] or 0

    total_collected = Payment.objects.filter(
        invoice__fee_structure__academic_year=current_year
    ).aggregate(total=Sum('amount'))['total'] or 0

    outstanding = total_invoiced - total_collected

    # Today's attendance
    present_today = Attendance.objects.filter(date=today, status='present').count()
    absent_today = Attendance.objects.filter(date=today, status='absent').count()

    # Recent announcements
    announcements = Announcement.objects.filter(
        is_published=True
    ).order_by('-created_at')[:5]

    # Overdue invoices
    overdue_invoices = Invoice.objects.filter(
        status__in=['unpaid', 'partial'],
        due_date__lt=today
    ).count()

    context = {
        'total_students': total_students,
        'total_staff': total_staff,
        'total_classes': total_classes,
        'nursery_count': nursery_count,
        'primary_count': primary_count,
        'secondary_count': secondary_count,
        'total_invoiced': total_invoiced,
        'total_collected': total_collected,
        'outstanding': outstanding,
        'present_today': present_today,
        'absent_today': absent_today,
        'announcements': announcements,
        'current_year': current_year,
        'current_term': current_term,
        'overdue_invoices': overdue_invoices,
        'today': today,
    }
    return render(request, 'dashboard/admin.html', context)


@login_required
def teacher_dashboard(request):
    from academics.models import TeacherSubjectAssignment, Term, Assignment
    from students.models import Attendance
    from communication.models import Announcement

    try:
        staff = request.user.staff_profile
    except Exception:
        staff = None

    current_term = Term.get_current()
    assignments_qs = []
    my_classes = []

    if staff and current_term:
        assignments_qs = TeacherSubjectAssignment.objects.filter(
            teacher=staff, term=current_term
        ).select_related('subject', 'class_level')
        my_classes = list({a.class_level for a in assignments_qs})

    today_attendance = Attendance.objects.filter(
        date=timezone.now().date(),
        marked_by=staff
    ).count() if staff else 0

    pending_assignments = Assignment.objects.filter(
        teacher=staff, status='open'
    ).count() if staff else 0

    announcements = Announcement.objects.filter(
        is_published=True,
        audience__in=['all', 'staff']
    ).order_by('-created_at')[:5]

    context = {
        'staff': staff,
        'current_term': current_term,
        'my_subjects': assignments_qs,
        'my_classes': my_classes,
        'today_attendance': today_attendance,
        'pending_assignments': pending_assignments,
        'announcements': announcements,
    }
    return render(request, 'dashboard/teacher.html', context)


@login_required
def student_dashboard(request):
    from academics.models import Grade, Term
    from students.models import Attendance
    from communication.models import Announcement

    try:
        student = request.user.student_profile
    except Exception:
        student = None

    current_term = Term.get_current()
    grades = []
    attendance_stats = {}

    if student and current_term:
        grades = Grade.objects.filter(
            student=student, term=current_term
        ).select_related('subject')

        total_days = Attendance.objects.filter(student=student, term=current_term).count()
        present_days = Attendance.objects.filter(student=student, term=current_term, status='present').count()
        attendance_stats = {
            'total': total_days,
            'present': present_days,
            'percentage': round((present_days / total_days * 100) if total_days else 0, 1)
        }

    announcements = Announcement.objects.filter(
        is_published=True,
        audience__in=['all', 'students']
    ).order_by('-created_at')[:5]

    context = {
        'student': student,
        'current_term': current_term,
        'grades': grades,
        'attendance_stats': attendance_stats,
        'announcements': announcements,
    }
    return render(request, 'dashboard/student.html', context)


@login_required
def parent_dashboard(request):
    from finance.models import Invoice
    from communication.models import Announcement

    try:
        parent = request.user.parent_profile
        children = parent.students.filter(status='active')
    except Exception:
        parent = None
        children = []

    unpaid_invoices = Invoice.objects.filter(
        student__in=children,
        status__in=['unpaid', 'partial']
    ) if children else []

    announcements = Announcement.objects.filter(
        is_published=True,
        audience__in=['all', 'parents']
    ).order_by('-created_at')[:5]

    context = {
        'parent': parent,
        'children': children,
        'unpaid_invoices': unpaid_invoices,
        'announcements': announcements,
    }
    return render(request, 'dashboard/parent.html', context)


@login_required
def accountant_dashboard(request):
    from finance.models import Invoice, Payment, Expense
    from academics.models import AcademicYear, Term
    from django.db.models import Sum

    current_year = AcademicYear.get_current()
    current_term = Term.get_current()
    today = timezone.now().date()

    total_invoiced = Invoice.objects.filter(
        fee_structure__academic_year=current_year
    ).aggregate(total=Sum('amount_due'))['total'] or 0

    total_collected = Payment.objects.filter(
        invoice__fee_structure__academic_year=current_year
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_expenses = Expense.objects.filter(
        academic_year=current_year
    ).aggregate(total=Sum('amount'))['total'] or 0

    overdue = Invoice.objects.filter(
        status__in=['unpaid', 'partial'],
        due_date__lt=today
    )

    recent_payments = Payment.objects.select_related(
        'invoice__student'
    ).order_by('-payment_date')[:10]

    context = {
        'total_invoiced': total_invoiced,
        'total_collected': total_collected,
        'outstanding': total_invoiced - total_collected,
        'total_expenses': total_expenses,
        'net_revenue': total_collected - total_expenses,
        'overdue_count': overdue.count(),
        'overdue_amount': overdue.aggregate(total=Sum('amount_due'))['total'] or 0,
        'recent_payments': recent_payments,
        'current_year': current_year,
        'current_term': current_term,
    }
    return render(request, 'dashboard/accountant.html', context)


@login_required
def teacher_dashboard_direct(request):
    return teacher_dashboard(request)


@login_required
def student_dashboard_direct(request):
    return student_dashboard(request)


@login_required
def parent_dashboard_direct(request):
    return parent_dashboard(request)


@login_required
def accountant_dashboard_direct(request):
    return accountant_dashboard(request)


def error_404(request, exception=None):
    """Custom 404 page."""
    return render(request, '404.html', status=404)


def error_500(request):
    """Custom 500 page."""
    return render(request, '500.html', status=500)
