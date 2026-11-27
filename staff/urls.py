from django.urls import path
from . import views

urlpatterns = [
    path('', views.staff_list, name='staff_list'),
    path('create/', views.staff_create, name='staff_create'),
    path('<int:pk>/', views.staff_detail, name='staff_detail'),
    path('<int:pk>/edit/', views.staff_edit, name='staff_edit'),
    path('<int:staff_pk>/qualifications/add/', views.add_qualification, name='add_qualification'),

    path('leave/apply/', views.leave_request_create, name='leave_request_create'),
    path('leave/<int:pk>/review/', views.leave_request_review, name='leave_request_review'),

    path('departments/', views.department_list, name='department_list'),
    path('departments/create/', views.department_create, name='department_create'),
    path('departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
]
