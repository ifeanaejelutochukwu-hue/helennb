from django.urls import path
from . import views

urlpatterns = [
    path('years/', views.academic_year_list, name='academic_year_list'),
    path('years/create/', views.academic_year_create, name='academic_year_create'),

    path('terms/', views.term_list, name='term_list'),
    path('terms/create/', views.term_create, name='term_create'),
    path('terms/<int:pk>/edit/', views.term_edit, name='term_edit'),

    path('classes/', views.class_list, name='class_list'),
    path('classes/create/', views.class_create, name='class_create'),
    path('classes/<int:pk>/edit/', views.class_edit, name='class_edit'),
    path('classes/<int:class_pk>/timetable/', views.timetable_view, name='timetable_view'),

    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/create/', views.subject_create, name='subject_create'),
    path('subjects/<int:pk>/edit/', views.subject_edit, name='subject_edit'),

    path('grades/', views.grade_list, name='grade_list'),
    path('grades/entry/<int:class_pk>/<int:subject_pk>/<int:term_pk>/', views.grade_entry, name='grade_entry'),

    path('timetable/create/', views.timetable_create, name='timetable_create'),

    path('assignments/', views.assignment_list, name='assignment_list'),
    path('assignments/create/', views.assignment_create, name='assignment_create'),
]
