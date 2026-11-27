"""
Finance Models - FeeStructure, Invoice, Payment, Expense
"""

from django.db import models
from django.utils import timezone


class FeeCategory(models.Model):
    """Types of fees: tuition, PTA levy, sports, etc."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_mandatory = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = 'Fee Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class FeeStructure(models.Model):
    """Defines how much each class owes per fee category per term."""
    class_level = models.ForeignKey('academics.ClassLevel', on_delete=models.CASCADE, related_name='fee_structures')
    fee_category = models.ForeignKey(FeeCategory, on_delete=models.CASCADE)
    academic_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    term = models.ForeignKey('academics.Term', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['class_level', 'fee_category', 'term']
        ordering = ['class_level', 'fee_category']

    def __str__(self):
        return f"{self.class_level} | {self.fee_category} | {self.term} | ₦{self.amount:,.2f}"


class Invoice(models.Model):
    STATUS_UNPAID = 'unpaid'
    STATUS_PARTIAL = 'partial'
    STATUS_PAID = 'paid'
    STATUS_OVERDUE = 'overdue'
    STATUS_WAIVED = 'waived'

    STATUS_CHOICES = [
        (STATUS_UNPAID, 'Unpaid'),
        (STATUS_PARTIAL, 'Partially Paid'),
        (STATUS_PAID, 'Paid'),
        (STATUS_OVERDUE, 'Overdue'),
        (STATUS_WAIVED, 'Waived'),
    ]

    invoice_number = models.CharField(max_length=30, unique=True, editable=False)
    student = models.ForeignKey('students.StudentProfile', on_delete=models.CASCADE, related_name='invoices')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_UNPAID)
    issued_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-issued_date']

    def __str__(self):
        return f"INV-{self.invoice_number} | {self.student} | ₦{self.amount_due:,.2f}"

    @property
    def balance(self):
        return self.amount_due - self.amount_paid

    @property
    def is_overdue(self):
        import datetime
        return self.status not in [self.STATUS_PAID, self.STATUS_WAIVED] and \
               self.due_date < datetime.date.today()

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            import datetime
            year = datetime.date.today().year
            count = Invoice.objects.filter(issued_date__year=year).count() + 1
            self.invoice_number = f"{year}{count:05d}"
        # Auto-update status based on payment
        if self.amount_paid >= self.amount_due:
            self.status = self.STATUS_PAID
        elif self.amount_paid > 0:
            self.status = self.STATUS_PARTIAL
        super().save(*args, **kwargs)


class Payment(models.Model):
    METHOD_CASH = 'cash'
    METHOD_BANK_TRANSFER = 'bank_transfer'
    METHOD_POS = 'pos'
    METHOD_ONLINE = 'online'
    METHOD_CHEQUE = 'cheque'

    METHOD_CHOICES = [
        (METHOD_CASH, 'Cash'),
        (METHOD_BANK_TRANSFER, 'Bank Transfer'),
        (METHOD_POS, 'POS'),
        (METHOD_ONLINE, 'Online Payment'),
        (METHOD_CHEQUE, 'Cheque'),
    ]

    receipt_number = models.CharField(max_length=30, unique=True, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=METHOD_CHOICES, default=METHOD_CASH)
    payment_date = models.DateField(default=timezone.now)
    reference = models.CharField(max_length=100, blank=True, help_text='Bank reference / transaction ID')
    received_by = models.ForeignKey(
        'staff.StaffProfile', on_delete=models.SET_NULL,
        null=True, blank=True
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f"RCPT-{self.receipt_number} | ₦{self.amount:,.2f} | {self.invoice.student}"

    def save(self, *args, **kwargs):
        if not self.receipt_number:
            import datetime
            year = datetime.date.today().year
            count = Payment.objects.filter(payment_date__year=year).count() + 1
            self.receipt_number = f"RCP{year}{count:05d}"
        super().save(*args, **kwargs)
        # Update the invoice amount_paid
        total_paid = sum(p.amount for p in self.invoice.payments.all())
        self.invoice.amount_paid = total_paid
        self.invoice.save()


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('salary', 'Staff Salary'),
        ('utilities', 'Utilities'),
        ('maintenance', 'Maintenance'),
        ('supplies', 'School Supplies'),
        ('equipment', 'Equipment'),
        ('transport', 'Transport'),
        ('events', 'Events & Activities'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.TextField(blank=True)
    receipt = models.FileField(upload_to='expenses/', blank=True, null=True)
    recorded_by = models.ForeignKey('staff.StaffProfile', on_delete=models.SET_NULL, null=True, blank=True)
    approved_by = models.ForeignKey(
        'staff.StaffProfile', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='approved_expenses'
    )
    academic_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.title} | ₦{self.amount:,.2f} | {self.date}"
