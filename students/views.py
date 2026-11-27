from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import StudentProfile, ParentGuardian, Attendance
from .forms import StudentForm, ParentGuardianForm, AttendanceForm, BulkAttendanceForm


def admin_or_teacher_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_admin or request.user.is_teacher):
            messages.error(request, "Access denied.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Student CRUD ────────────────────────────────────────────────────────────

@login_required
def student_list(request):
    qs = StudentProfile.objects.select_related('current_class').all()
    q = request.GET.get('q', '')
    section = request.GET.get('section', '')
    status = request.GET.get('status', 'active')

    if q:
        qs = qs.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(admission_number__icontains=q) | Q(student_id__icontains=q)
        )
    if section:
        qs = qs.filter(current_class__section=section)
    if status:
        qs = qs.filter(status=status)

    return render(request, 'students/student_list.html', {
        'students': qs,
        'query': q,
        'section': section,
        'status': status,
    })


@login_required
def student_detail(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    grades = student.grades.select_related('subject', 'term').order_by('-term__academic_year', 'term__name')
    attendance = student.attendance_records.select_related('term').order_by('-date')[:30]
    invoices = student.invoices.select_related('fee_structure__fee_category').order_by('-issued_date')
    parents = student.parents.all()
    return render(request, 'students/student_detail.html', {
        'student': student,
        'grades': grades,
        'attendance': attendance,
        'invoices': invoices,
        'parents': parents,
    })


@login_required
def student_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('student_list')
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"Student {student.get_full_name()} enrolled successfully. ID: {student.student_id}")
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Enroll New Student'})


@login_required
def student_edit(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('student_list')
    student = get_object_or_404(StudentProfile, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student record updated.")
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student', 'student': student})


@login_required
def student_delete(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('student_list')
    student = get_object_or_404(StudentProfile, pk=pk)
    if request.method == 'POST':
        name = student.get_full_name()
        student.delete()
        messages.success(request, f"Student {name} deleted.")
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


# ── Parent CRUD ─────────────────────────────────────────────────────────────

@login_required
def parent_list(request):
    parents = ParentGuardian.objects.prefetch_related('students').all()
    q = request.GET.get('q', '')
    if q:
        parents = parents.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(phone__icontains=q)
        )
    return render(request, 'students/parent_list.html', {'parents': parents, 'query': q})


@login_required
def parent_create(request, student_pk=None):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('parent_list')
    student = get_object_or_404(StudentProfile, pk=student_pk) if student_pk else None
    if request.method == 'POST':
        form = ParentGuardianForm(request.POST)
        if form.is_valid():
            parent = form.save()
            if student:
                parent.students.add(student)
            messages.success(request, "Parent/Guardian added.")
            return redirect('student_detail', pk=student_pk) if student_pk else redirect('parent_list')
    else:
        form = ParentGuardianForm()
    return render(request, 'students/parent_form.html', {'form': form, 'student': student})


# ── Attendance ───────────────────────────────────────────────────────────────

@login_required
def attendance_list(request):
    from academics.models import ClassLevel, Term
    classes = ClassLevel.objects.all()
    terms = Term.objects.all()
    selected_class = request.GET.get('class_id')
    selected_date = request.GET.get('date')

    attendance_qs = Attendance.objects.select_related('student', 'term').order_by('-date')

    if selected_class:
        attendance_qs = attendance_qs.filter(student__current_class_id=selected_class)
    if selected_date:
        attendance_qs = attendance_qs.filter(date=selected_date)

    return render(request, 'students/attendance_list.html', {
        'attendance_records': attendance_qs[:100],
        'classes': classes,
        'terms': terms,
        'selected_class': selected_class,
        'selected_date': selected_date,
    })


@login_required
def bulk_attendance(request, class_pk):
    from academics.models import ClassLevel, Term
    class_level = get_object_or_404(ClassLevel, pk=class_pk)
    students = StudentProfile.objects.filter(current_class=class_level, status='active')
    current_term = Term.get_current()

    if request.method == 'POST':
        date = request.POST.get('date')
        term_id = request.POST.get('term')
        term = get_object_or_404(Term, pk=term_id)

        try:
            staff = request.user.staff_profile
        except Exception:
            staff = None

        saved = 0
        for student in students:
            status = request.POST.get(f'status_{student.pk}', 'absent')
            remark = request.POST.get(f'remark_{student.pk}', '')
            Attendance.objects.update_or_create(
                student=student, date=date,
                defaults={'status': status, 'term': term, 'marked_by': staff, 'remark': remark}
            )
            saved += 1
        messages.success(request, f"Attendance marked for {saved} students.")
        return redirect('attendance_list')

    return render(request, 'students/bulk_attendance.html', {
        'class_level': class_level,
        'students': students,
        'current_term': current_term,
    })
