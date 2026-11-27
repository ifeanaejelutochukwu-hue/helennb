from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Announcement, SchoolEvent, CircularLetter
from .forms import AnnouncementForm, SchoolEventForm, CircularLetterForm


@login_required
def announcement_list(request):
    role = request.user.role
    # filter by audience
    audience_map = {
        'admin': ['all', 'staff', 'students', 'parents', 'nursery', 'primary', 'secondary'],
        'teacher': ['all', 'staff'],
        'student': ['all', 'students'],
        'parent': ['all', 'parents'],
        'accountant': ['all', 'staff'],
    }
    allowed = audience_map.get(role, ['all'])
    announcements = Announcement.objects.filter(is_published=True, audience__in=allowed).order_by('-created_at')
    return render(request, 'communication/announcement_list.html', {'announcements': announcements})


@login_required
def announcement_create(request):
    if not (request.user.is_admin or request.user.is_teacher):
        messages.error(request, "Access denied.")
        return redirect('announcement_list')
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, request.FILES)
        if form.is_valid():
            ann = form.save(commit=False)
            try:
                ann.published_by = request.user.staff_profile
            except Exception:
                pass
            ann.save()
            messages.success(request, "Announcement published.")
            return redirect('announcement_list')
    else:
        form = AnnouncementForm()
    return render(request, 'communication/announcement_form.html', {'form': form, 'title': 'New Announcement'})


@login_required
def announcement_detail(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    return render(request, 'communication/announcement_detail.html', {'announcement': ann})


@login_required
def announcement_edit(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('announcement_list')
    form = AnnouncementForm(request.POST or None, request.FILES or None, instance=ann)
    if form.is_valid():
        form.save()
        messages.success(request, "Announcement updated.")
        return redirect('announcement_list')
    return render(request, 'communication/announcement_form.html', {'form': form, 'title': 'Edit Announcement'})


@login_required
def event_list(request):
    events = SchoolEvent.objects.all().order_by('start_date')
    return render(request, 'communication/event_list.html', {'events': events})


@login_required
def event_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('event_list')
    if request.method == 'POST':
        form = SchoolEventForm(request.POST)
        if form.is_valid():
            ev = form.save(commit=False)
            try:
                ev.organized_by = request.user.staff_profile
            except Exception:
                pass
            ev.save()
            messages.success(request, "Event created.")
            return redirect('event_list')
    else:
        form = SchoolEventForm()
    return render(request, 'communication/event_form.html', {'form': form, 'title': 'New Event'})


@login_required
def circular_list(request):
    circulars = CircularLetter.objects.all().order_by('-date_issued')
    return render(request, 'communication/circular_list.html', {'circulars': circulars})


@login_required
def circular_create(request):
    if not request.user.is_admin:
        messages.error(request, "Access denied.")
        return redirect('circular_list')
    if request.method == 'POST':
        form = CircularLetterForm(request.POST, request.FILES)
        if form.is_valid():
            circ = form.save(commit=False)
            try:
                circ.issued_by = request.user.staff_profile
            except Exception:
                pass
            circ.save()
            form.save_m2m()
            messages.success(request, "Circular issued.")
            return redirect('circular_list')
    else:
        form = CircularLetterForm()
    return render(request, 'communication/circular_form.html', {'form': form, 'title': 'Issue Circular'})
