from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('create/', views.student_create, name='student_create'),
    path('<int:pk>/', views.student_detail, name='student_detail'),
    path('<int:pk>/edit/', views.student_edit, name='student_edit'),
    path('<int:pk>/delete/', views.student_delete, name='student_delete'),

    path('parents/', views.parent_list, name='parent_list'),
    path('parents/create/', views.parent_create, name='parent_create'),
    path('parents/create/<int:student_pk>/', views.parent_create, name='parent_create_for_student'),

    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/bulk/<int:class_pk>/', views.bulk_attendance, name='bulk_attendance'),
]
