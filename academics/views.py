from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import AcademicYear, Term, ClassLevel, Subject, Grade, Assignment, Timetable, TeacherSubjectAssignment
from .forms import AcademicYearForm, TermForm, ClassLevelForm, SubjectForm, GradeForm, AssignmentForm, TimetableForm


@login_required
def academic_year_list(request):
    years = AcademicYear.objects.all()
    return render(request, 'academics/year_list.html', {'years': years})


@login_required
def academic_year_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('academic_year_list')
    form = AcademicYearForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Academic year created.")
        return redirect('academic_year_list')
    return render(request, 'academics/year_form.html', {'form': form, 'title': 'New Academic Year'})


@login_required
def term_list(request):
    terms = Term.objects.select_related('academic_year').all()
    return render(request, 'academics/term_list.html', {'terms': terms})


@login_required
def term_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('term_list')
    form = TermForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Term created.")
        return redirect('term_list')
    return render(request, 'academics/term_form.html', {'form': form, 'title': 'New Term'})


@login_required
def term_edit(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('term_list')
    term = get_object_or_404(Term, pk=pk)
    form = TermForm(request.POST or None, instance=term)
    if form.is_valid():
        form.save()
        messages.success(request, "Term updated.")
        return redirect('term_list')
    return render(request, 'academics/term_form.html', {'form': form, 'title': 'Edit Term'})


@login_required
def class_list(request):
    classes = ClassLevel.objects.select_related('class_teacher').all()
    return render(request, 'academics/class_list.html', {'classes': classes})


@login_required
def class_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('class_list')
    form = ClassLevelForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Class created.")
        return redirect('class_list')
    return render(request, 'academics/class_form.html', {'form': form, 'title': 'New Class'})


@login_required
def class_edit(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('class_list')
    cls = get_object_or_404(ClassLevel, pk=pk)
    form = ClassLevelForm(request.POST or None, instance=cls)
    if form.is_valid():
        form.save()
        messages.success(request, "Class updated.")
        return redirect('class_list')
    return render(request, 'academics/class_form.html', {'form': form, 'title': 'Edit Class', 'class': cls})


@login_required
def subject_list(request):
    subjects = Subject.objects.prefetch_related('class_levels').all()
    return render(request, 'academics/subject_list.html', {'subjects': subjects})


@login_required
def subject_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('subject_list')
    form = SubjectForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Subject created.")
        return redirect('subject_list')
    return render(request, 'academics/subject_form.html', {'form': form, 'title': 'New Subject'})


@login_required
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('subject_list')
    form = SubjectForm(request.POST or None, instance=subject)
    if form.is_valid():
        form.save()
        messages.success(request, "Subject updated.")
        return redirect('subject_list')
    return render(request, 'academics/subject_form.html', {'form': form, 'title': 'Edit Subject'})


# ── Grades ──────────────────────────────────────────────────────────────────

@login_required
def grade_list(request):
    from students.models import StudentProfile
    classes = ClassLevel.objects.all()
    terms = Term.objects.all()
    selected_class = request.GET.get('class_id')
    selected_term = request.GET.get('term_id')

    grades = Grade.objects.select_related('student', 'subject', 'term', 'class_level')

    if selected_class:
        grades = grades.filter(class_level_id=selected_class)
    if selected_term:
        grades = grades.filter(term_id=selected_term)

    return render(request, 'academics/grade_list.html', {
        'grades': grades,
        'classes': classes,
        'terms': terms,
        'selected_class': selected_class,
        'selected_term': selected_term,
    })


@login_required
def grade_entry(request, class_pk, subject_pk, term_pk):
    """Bulk grade entry for a class/subject/term combination."""
    class_level = get_object_or_404(ClassLevel, pk=class_pk)
    subject = get_object_or_404(Subject, pk=subject_pk)
    term = get_object_or_404(Term, pk=term_pk)
    from students.models import StudentProfile

    students = StudentProfile.objects.filter(current_class=class_level, status='active').order_by('last_name', 'first_name')

    existing_grades = {g.student_id: g for g in Grade.objects.filter(
        class_level=class_level, subject=subject, term=term
    )}

    try:
        teacher = request.user.staff_profile
    except Exception:
        teacher = None

    if request.method == 'POST':
        saved = 0
        for student in students:
            ca1 = request.POST.get(f'ca1_{student.pk}', 0) or 0
            ca2 = request.POST.get(f'ca2_{student.pk}', 0) or 0
            exam = request.POST.get(f'exam_{student.pk}', 0) or 0
            remarks = request.POST.get(f'remarks_{student.pk}', '')

            Grade.objects.update_or_create(
                student=student, subject=subject, term=term,
                defaults={
                    'academic_year': term.academic_year,
                    'class_level': class_level,
                    'ca1': ca1, 'ca2': ca2, 'exam': exam,
                    'remarks': remarks, 'teacher': teacher
                }
            )
            saved += 1
        messages.success(request, f"Grades saved for {saved} students.")
        return redirect('grade_list')

    return render(request, 'academics/grade_entry.html', {
        'class_level': class_level,
        'subject': subject,
        'term': term,
        'students': students,
        'existing_grades': existing_grades,
    })


# ── Timetable ───────────────────────────────────────────────────────────────

@login_required
def timetable_view(request, class_pk):
    class_level = get_object_or_404(ClassLevel, pk=class_pk)
    current_term = Term.get_current()
    slots = Timetable.objects.filter(
        class_level=class_level, term=current_term
    ).select_related('subject', 'teacher').order_by('day', 'start_time')

    days = ['MON', 'TUE', 'WED', 'THU', 'FRI']
    day_labels = [
        ('MON', 'Monday'), ('TUE', 'Tuesday'), ('WED', 'Wednesday'),
        ('THU', 'Thursday'), ('FRI', 'Friday'),
    ]
    timetable_data = {day: [s for s in slots if s.day == day] for day in days}

    return render(request, 'academics/timetable.html', {
        'class_level': class_level,
        'timetable_data': timetable_data,
        'current_term': current_term,
        'days': days,
        'day_labels': day_labels,
    })


@login_required
def timetable_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('class_list')
    form = TimetableForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Timetable slot added.")
        return redirect('class_list')
    return render(request, 'academics/timetable_form.html', {'form': form})


# ── Assignments ──────────────────────────────────────────────────────────────

@login_required
def assignment_list(request):
    if request.user.is_teacher:
        try:
            staff = request.user.staff_profile
            assignments = Assignment.objects.filter(teacher=staff).select_related('subject', 'class_level', 'term')
        except Exception:
            assignments = Assignment.objects.none()
    else:
        assignments = Assignment.objects.all().select_related('subject', 'class_level', 'term')
    return render(request, 'academics/assignment_list.html', {'assignments': assignments})


@login_required
def assignment_create(request):
    form = AssignmentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        assignment = form.save(commit=False)
        try:
            assignment.teacher = request.user.staff_profile
        except Exception:
            pass
        assignment.save()
        messages.success(request, "Assignment created.")
        return redirect('assignment_list')
    return render(request, 'academics/assignment_form.html', {'form': form, 'title': 'New Assignment'})
