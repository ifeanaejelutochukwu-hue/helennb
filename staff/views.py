from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import StaffProfile, Department, Qualification, LeaveRequest
from .forms import StaffForm, DepartmentForm, QualificationForm, LeaveRequestForm, LeaveReviewForm


@login_required
def staff_list(request):
    staff = StaffProfile.objects.select_related('department', 'user').filter(status='active')
    q = request.GET.get('q', '')
    department = request.GET.get('department', '')
    role = request.GET.get('role', '')

    if q:
        staff = staff.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(staff_id__icontains=q) | Q(email__icontains=q)
        )
    if department:
        staff = staff.filter(department_id=department)
    if role:
        staff = staff.filter(role=role)

    departments = Department.objects.all()
    return render(request, 'staff/staff_list.html', {
        'staff_members': staff,
        'departments': departments,
        'query': q,
        'selected_department': department,
        'selected_role': role,
        'role_choices': StaffProfile.ROLE_CHOICES,
    })


@login_required
def staff_detail(request, pk):
    staff = get_object_or_404(StaffProfile, pk=pk)
    qualifications = staff.qualifications.all()
    leave_requests = staff.leave_requests.order_by('-created_at')[:10]
    subject_assignments = staff.subject_assignments.select_related('subject', 'class_level').order_by('-term__academic_year')[:10]
    return render(request, 'staff/staff_detail.html', {
        'staff': staff,
        'qualifications': qualifications,
        'leave_requests': leave_requests,
        'subject_assignments': subject_assignments,
    })


@login_required
def staff_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('staff_list')
    if request.method == 'POST':
        form = StaffForm(request.POST, request.FILES)
        if form.is_valid():
            staff = form.save()
            messages.success(request, f"Staff member {staff.get_full_name()} added. ID: {staff.staff_id}")
            return redirect('staff_detail', pk=staff.pk)
    else:
        form = StaffForm()
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Add Staff Member'})


@login_required
def staff_edit(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('staff_list')
    staff = get_object_or_404(StaffProfile, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST, request.FILES, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, "Staff record updated.")
            return redirect('staff_detail', pk=staff.pk)
    else:
        form = StaffForm(instance=staff)
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Edit Staff', 'staff': staff})


@login_required
def add_qualification(request, staff_pk):
    staff = get_object_or_404(StaffProfile, pk=staff_pk)
    if request.method == 'POST':
        form = QualificationForm(request.POST, request.FILES)
        if form.is_valid():
            qual = form.save(commit=False)
            qual.staff = staff
            qual.save()
            messages.success(request, "Qualification added.")
            return redirect('staff_detail', pk=staff_pk)
    else:
        form = QualificationForm()
    return render(request, 'staff/qualification_form.html', {'form': form, 'staff': staff})


@login_required
def leave_request_create(request):
    try:
        staff = request.user.staff_profile
    except Exception:
        messages.error(request, "Staff profile not found.")
        return redirect('dashboard')
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.staff = staff
            leave.save()
            messages.success(request, "Leave request submitted.")
            return redirect('staff_detail', pk=staff.pk)
    else:
        form = LeaveRequestForm()
    return render(request, 'staff/leave_form.html', {'form': form})


@login_required
def leave_request_review(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('dashboard')
    leave = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == 'POST':
        form = LeaveReviewForm(request.POST, instance=leave)
        if form.is_valid():
            reviewed = form.save(commit=False)
            try:
                reviewed.reviewed_by = request.user.staff_profile
            except Exception:
                pass
            reviewed.save()
            messages.success(request, "Leave request reviewed.")
            return redirect('staff_list')
    else:
        form = LeaveReviewForm(instance=leave)
    return render(request, 'staff/leave_review.html', {'form': form, 'leave': leave})


@login_required
def department_list(request):
    departments = Department.objects.prefetch_related('staff').all()
    return render(request, 'staff/department_list.html', {'departments': departments})


@login_required
def department_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('department_list')
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Department created.")
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'staff/department_form.html', {'form': form})


@login_required
def department_edit(request, pk):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('department_list')
    from django.shortcuts import get_object_or_404
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=dept)
        if form.is_valid():
            form.save()
            messages.success(request, "Department updated.")
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=dept)
    return render(request, 'staff/department_form.html', {'form': form, 'dept': dept})
