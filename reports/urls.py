from django.urls import path
from . import views

urlpatterns = [
    path('', views.reports_home, name='reports_home'),
    path('result/<int:student_pk>/<int:term_pk>/', views.student_result_sheet, name='student_result_sheet'),
    path('class-result/<int:class_pk>/<int:term_pk>/', views.class_result_report, name='class_result_report'),
    path('attendance/<int:class_pk>/<int:term_pk>/', views.attendance_report, name='attendance_report'),
    path('receipt/<int:payment_pk>/', views.fee_receipt_pdf, name='fee_receipt_pdf'),
]
