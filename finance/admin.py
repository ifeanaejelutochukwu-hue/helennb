from django.contrib import admin
from .models import FeeCategory, FeeStructure, Invoice, Payment, Expense


@admin.register(FeeCategory)
class FeeCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_mandatory']


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ['class_level', 'fee_category', 'term', 'amount', 'due_date']
    list_filter = ['term', 'fee_category', 'class_level']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'student', 'amount_due', 'amount_paid', 'status', 'issued_date']
    list_filter = ['status', 'fee_structure__term']
    search_fields = ['invoice_number', 'student__first_name', 'student__last_name']
    readonly_fields = ['invoice_number']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'invoice', 'amount', 'payment_method', 'payment_date']
    readonly_fields = ['receipt_number']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'amount', 'date', 'academic_year']
    list_filter = ['category', 'academic_year']
