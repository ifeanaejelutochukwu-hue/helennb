from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from .models import FeeCategory, FeeStructure, Invoice, Payment, Expense
from .forms import FeeCategoryForm, FeeStructureForm, InvoiceForm, PaymentForm, ExpenseForm


def finance_access(request):
    return request.user.is_admin or request.user.is_accountant


@login_required
def fee_category_list(request):
    categories = FeeCategory.objects.all()
    return render(request, 'finance/fee_category_list.html', {'categories': categories})


@login_required
def fee_category_create(request):
    if not finance_access(request):
        messages.error(request, "Access denied.")
        return redirect('dashboard')
    form = FeeCategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Fee category created.")
        return redirect('fee_category_list')
    return render(request, 'finance/fee_category_form.html', {'form': form, 'title': 'New Fee Category'})


@login_required
def fee_category_edit(request, pk):
    if not finance_access(request):
        messages.error(request, "Access denied.")
        return redirect('fee_category_list')
    category = get_object_or_404(FeeCategory, pk=pk)
    form = FeeCategoryForm(request.POST or None, instance=category)
    if form.is_valid():
        form.save()
        messages.success(request, "Fee category updated.")
        return redirect('fee_category_list')
    return render(request, 'finance/fee_category_form.html', {'form': form, 'title': 'Edit Fee Category'})


@login_required
def fee_structure_list(request):
    structures = FeeStructure.objects.select_related('class_level', 'fee_category', 'term').all()
    return render(request, 'finance/fee_structure_list.html', {'structures': structures})


@login_required
def fee_structure_create(request):
    if not finance_access(request):
        messages.error(request, "Access denied.")
        return redirect('dashboard')
    form = FeeStructureForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Fee structure created.")
        return redirect('fee_structure_list')
    return render(request, 'finance/fee_structure_form.html', {'form': form, 'title': 'New Fee Structure'})


@login_required
def invoice_list(request):
    invoices = Invoice.objects.select_related(
        'student', 'fee_structure__fee_category', 'fee_structure__term'
    ).all()

    q = request.GET.get('q', '')
    status = request.GET.get('status', '')

    if q:
        invoices = invoices.filter(
            Q(student__first_name__icontains=q) |
            Q(student__last_name__icontains=q) |
            Q(invoice_number__icontains=q)
        )
    if status:
        invoices = invoices.filter(status=status)

    return render(request, 'finance/invoice_list.html', {
        'invoices': invoices,
        'query': q,
        'status': status,
        'status_choices': Invoice.STATUS_CHOICES,
    })


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    payments = invoice.payments.order_by('-payment_date')
    return render(request, 'finance/invoice_detail.html', {
        'invoice': invoice,
        'payments': payments,
    })


@login_required
def invoice_create(request):
    if not finance_access(request):
        messages.error(request, "Access denied.")
        return redirect('invoice_list')
    form = InvoiceForm(request.POST or None)
    if form.is_valid():
        invoice = form.save()
        messages.success(request, f"Invoice {invoice.invoice_number} created.")
        return redirect('invoice_detail', pk=invoice.pk)
    return render(request, 'finance/invoice_form.html', {'form': form, 'title': 'New Invoice'})


@login_required
def payment_create(request, invoice_pk=None):
    if not finance_access(request):
        messages.error(request, "Access denied.")
        return redirect('invoice_list')
    invoice = get_object_or_404(Invoice, pk=invoice_pk) if invoice_pk else None

    initial = {}
    if invoice:
        initial['invoice'] = invoice
        initial['amount'] = invoice.balance

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            try:
                payment.received_by = request.user.staff_profile
            except Exception:
                pass
            payment.save()
            messages.success(request, f"Payment recorded. Receipt: {payment.receipt_number}")
            return redirect('invoice_detail', pk=payment.invoice.pk)
    else:
        form = PaymentForm(initial=initial)
    return render(request, 'finance/payment_form.html', {'form': form, 'invoice': invoice})


@login_required
def expense_list(request):
    expenses = Expense.objects.select_related('academic_year', 'recorded_by').all()
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0
    return render(request, 'finance/expense_list.html', {
        'expenses': expenses,
        'total': total,
    })


@login_required
def expense_create(request):
    if not finance_access(request):
        messages.error(request, "Access denied.")
        return redirect('expense_list')
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            try:
                expense.recorded_by = request.user.staff_profile
            except Exception:
                pass
            expense.save()
            messages.success(request, "Expense recorded.")
            return redirect('expense_list')
    else:
        form = ExpenseForm()
    return render(request, 'finance/expense_form.html', {'form': form, 'title': 'Record Expense'})


@login_required
def finance_overview(request):
    from academics.models import AcademicYear, Term
    current_year = AcademicYear.get_current()
    current_term = Term.get_current()

    total_invoiced = Invoice.objects.filter(
        fee_structure__academic_year=current_year
    ).aggregate(total=Sum('amount_due'))['total'] or 0

    total_collected = Payment.objects.filter(
        invoice__fee_structure__academic_year=current_year
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_expenses = Expense.objects.filter(
        academic_year=current_year
    ).aggregate(total=Sum('amount'))['total'] or 0

    by_status = {
        'paid': Invoice.objects.filter(fee_structure__academic_year=current_year, status='paid').count(),
        'partial': Invoice.objects.filter(fee_structure__academic_year=current_year, status='partial').count(),
        'unpaid': Invoice.objects.filter(fee_structure__academic_year=current_year, status='unpaid').count(),
        'overdue': Invoice.objects.filter(fee_structure__academic_year=current_year, status='overdue').count(),
    }

    return render(request, 'finance/overview.html', {
        'total_invoiced': total_invoiced,
        'total_collected': total_collected,
        'outstanding': total_invoiced - total_collected,
        'total_expenses': total_expenses,
        'net': total_collected - total_expenses,
        'by_status': by_status,
        'current_year': current_year,
        'current_term': current_term,
        'collection_pct': round((total_collected / total_invoiced * 100) if total_invoiced else 0, 1),
    })
