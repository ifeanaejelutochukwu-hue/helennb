from django.urls import path
from . import views

urlpatterns = [
    path('', views.finance_overview, name='finance_overview'),
    path('categories/', views.fee_category_list, name='fee_category_list'),
    path('categories/create/', views.fee_category_create, name='fee_category_create'),
    path('categories/<int:pk>/edit/', views.fee_category_edit, name='fee_category_edit'),
    path('structures/', views.fee_structure_list, name='fee_structure_list'),
    path('structures/create/', views.fee_structure_create, name='fee_structure_create'),
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/create/', views.invoice_create, name='invoice_create'),
    path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('payments/create/', views.payment_create, name='payment_create'),
    path('payments/create/<int:invoice_pk>/', views.payment_create, name='payment_create_for_invoice'),
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
]
