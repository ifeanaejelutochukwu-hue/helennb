"""
Reports - result sheets, transcripts, fee receipts as PDF
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


def get_brand_colors():
    return {
        'yellow': colors.HexColor('#FFD700'),
        'red': colors.HexColor('#CC0000'),
        'navy': colors.HexColor('#1A237E'),
        'light_yellow': colors.HexColor('#FFFDE7'),
        'white': colors.white,
        'black': colors.black,
        'grey': colors.HexColor('#F5F5F5'),
    }


@login_required
def reports_home(request):
    from academics.models import ClassLevel, Term, AcademicYear
    from students.models import StudentProfile
    classes = ClassLevel.objects.all()
    terms = Term.objects.all()
    years = AcademicYear.objects.all()
    return render(request, 'reports/home.html', {
        'classes': classes,
        'terms': terms,
        'years': years,
    })


@login_required
def student_result_sheet(request, student_pk, term_pk):
    """Generate a beautifully formatted PDF result sheet."""
    from students.models import StudentProfile
    from academics.models import Grade, Term, ClassLevel
    from django.conf import settings
    import os

    student = get_object_or_404(StudentProfile, pk=student_pk)
    term = get_object_or_404(Term, pk=term_pk)
    grades = Grade.objects.filter(student=student, term=term).select_related('subject').order_by('subject__name')

    if not grades.exists():
        messages.warning(request, "No grades found for this student in the selected term.")
        return redirect('reports_home')

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1.5*cm, leftMargin=1.5*cm,
        topMargin=1*cm, bottomMargin=1*cm
    )

    C = get_brand_colors()
    styles = getSampleStyleSheet()
    elements = []

    # ── Header ──────────────────────────────────────────────────────────────
    title_style = ParagraphStyle('Title', fontSize=16, alignment=TA_CENTER,
                                  fontName='Helvetica-Bold', textColor=C['navy'],
                                  spaceAfter=2)
    subtitle_style = ParagraphStyle('Sub', fontSize=11, alignment=TA_CENTER,
                                     fontName='Helvetica', textColor=C['red'], spaceAfter=2)
    motto_style = ParagraphStyle('Motto', fontSize=9, alignment=TA_CENTER,
                                  fontName='Helvetica-Oblique', textColor=C['navy'], spaceAfter=6)
    label_style = ParagraphStyle('Label', fontSize=9, fontName='Helvetica-Bold', textColor=C['navy'])
    value_style = ParagraphStyle('Value', fontSize=9, fontName='Helvetica')

    elements.append(Paragraph("HELEN B PRIVATE SCHOOL", title_style))
    elements.append(Paragraph("Nursery | Primary | Secondary", subtitle_style))
    elements.append(Paragraph("MOTTO: GOD'S CHOSEN VESSEL", motto_style))
    elements.append(HRFlowable(width="100%", thickness=3, color=C['red']))
    elements.append(Spacer(1, 0.3*cm))

    report_title = ParagraphStyle('RT', fontSize=13, alignment=TA_CENTER,
                                   fontName='Helvetica-Bold', textColor=C['white'],
                                   backColor=C['navy'], spaceBefore=4, spaceAfter=4,
                                   borderPadding=6)
    elements.append(Paragraph("STUDENT REPORT CARD", report_title))
    elements.append(Spacer(1, 0.3*cm))

    # ── Student Info ─────────────────────────────────────────────────────────
    info_data = [
        [Paragraph('<b>Student Name:</b>', label_style),
         Paragraph(student.get_full_name().upper(), value_style),
         Paragraph('<b>Admission No:</b>', label_style),
         Paragraph(student.admission_number, value_style)],
        [Paragraph('<b>Class:</b>', label_style),
         Paragraph(str(student.current_class), value_style),
         Paragraph('<b>Term:</b>', label_style),
         Paragraph(str(term), value_style)],
        [Paragraph('<b>Student ID:</b>', label_style),
         Paragraph(student.student_id, value_style),
         Paragraph('<b>Academic Year:</b>', label_style),
         Paragraph(str(term.academic_year), value_style)],
    ]

    info_table = Table(info_data, colWidths=[3.5*cm, 5.5*cm, 3.5*cm, 5.5*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C['light_yellow']),
        ('BOX', (0, 0), (-1, -1), 1, C['navy']),
        ('GRID', (0, 0), (-1, -1), 0.5, C['navy']),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.4*cm))

    # ── Grades Table ─────────────────────────────────────────────────────────
    header_style = ParagraphStyle('TH', fontSize=9, fontName='Helvetica-Bold',
                                   textColor=C['white'], alignment=TA_CENTER)
    cell_style = ParagraphStyle('TD', fontSize=9, fontName='Helvetica', alignment=TA_CENTER)

    grade_rows = [[
        Paragraph('S/N', header_style),
        Paragraph('SUBJECT', header_style),
        Paragraph('1ST CA (20)', header_style),
        Paragraph('2ND CA (20)', header_style),
        Paragraph('EXAM (60)', header_style),
        Paragraph('TOTAL (100)', header_style),
        Paragraph('GRADE', header_style),
        Paragraph('REMARK', header_style),
    ]]

    total_score = 0
    for i, grade in enumerate(grades, 1):
        grade_rows.append([
            Paragraph(str(i), cell_style),
            Paragraph(grade.subject.name, ParagraphStyle('SubName', fontSize=9, fontName='Helvetica', alignment=TA_LEFT)),
            Paragraph(str(grade.ca1), cell_style),
            Paragraph(str(grade.ca2), cell_style),
            Paragraph(str(grade.exam), cell_style),
            Paragraph(f'<b>{grade.total}</b>', ParagraphStyle('Tot', fontSize=9, fontName='Helvetica-Bold', alignment=TA_CENTER)),
            Paragraph(f'<b>{grade.grade_letter}</b>', ParagraphStyle('GL', fontSize=9, fontName='Helvetica-Bold',
                       textColor=C['navy'] if grade.grade_letter in ['A','B','C'] else C['red'], alignment=TA_CENTER)),
            Paragraph(grade.grade_remark, cell_style),
        ])
        total_score += float(grade.total)

    avg = round(total_score / len(grades), 1) if grades else 0
    grade_rows.append([
        '', Paragraph('<b>AVERAGE</b>', ParagraphStyle('Avg', fontSize=9, fontName='Helvetica-Bold', alignment=TA_LEFT)),
        '', '', '',
        Paragraph(f'<b>{avg}</b>', ParagraphStyle('AvgT', fontSize=9, fontName='Helvetica-Bold', alignment=TA_CENTER)),
        Paragraph(f'<b>{_grade_from_score(avg)}</b>', ParagraphStyle('AvgG', fontSize=9, fontName='Helvetica-Bold',
                   textColor=C['navy'], alignment=TA_CENTER)),
        '',
    ])

    col_widths = [1*cm, 4.5*cm, 2.2*cm, 2.2*cm, 2.2*cm, 2.5*cm, 1.8*cm, 2.1*cm]
    grades_table = Table(grade_rows, colWidths=col_widths, repeatRows=1)
    grades_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), C['navy']),
        ('BACKGROUND', (0, -1), (-1, -1), C['light_yellow']),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [C['white'], C['grey']]),
        ('GRID', (0, 0), (-1, -1), 0.5, C['navy']),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(grades_table)
    elements.append(Spacer(1, 0.4*cm))

    # ── Grade Key ────────────────────────────────────────────────────────────
    key_data = [
        [Paragraph('<b>GRADING KEY</b>', ParagraphStyle('GK', fontSize=8, fontName='Helvetica-Bold', textColor=C['navy'])),
         Paragraph('A = 75–100 (Excellent)', ParagraphStyle('gk', fontSize=8, fontName='Helvetica')),
         Paragraph('B = 65–74 (Very Good)', ParagraphStyle('gk', fontSize=8, fontName='Helvetica')),
         Paragraph('C = 55–64 (Good)', ParagraphStyle('gk', fontSize=8, fontName='Helvetica')),
         Paragraph('D = 45–54 (Pass)', ParagraphStyle('gk', fontSize=8, fontName='Helvetica')),
         Paragraph('F = 0–44 (Fail)', ParagraphStyle('gk', fontSize=8, fontName='Helvetica', textColor=C['red']))]
    ]
    key_table = Table(key_data, colWidths=[3*cm, 3*cm, 3*cm, 2.5*cm, 2.5*cm, 2.5*cm])
    key_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C['light_yellow']),
        ('BOX', (0, 0), (-1, -1), 0.5, C['navy']),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(key_table)
    elements.append(Spacer(1, 0.5*cm))

    # ── Signatures ───────────────────────────────────────────────────────────
    sig_data = [[
        Paragraph("_______________________\nClass Teacher's Signature", ParagraphStyle('Sig', fontSize=8, fontName='Helvetica', alignment=TA_CENTER, leading=14)),
        Paragraph("_______________________\nHead Teacher's Signature", ParagraphStyle('Sig', fontSize=8, fontName='Helvetica', alignment=TA_CENTER, leading=14)),
        Paragraph("_______________________\nParent / Guardian Signature", ParagraphStyle('Sig', fontSize=8, fontName='Helvetica', alignment=TA_CENTER, leading=14)),
    ]]
    sig_table = Table(sig_data, colWidths=[6*cm, 6*cm, 6*cm])
    sig_table.setStyle(TableStyle([
        ('TOPPADDING', (0, 0), (-1, -1), 20),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elements.append(sig_table)

    elements.append(Spacer(1, 0.3*cm))
    elements.append(HRFlowable(width="100%", thickness=2, color=C['red']))
    footer = ParagraphStyle('Footer', fontSize=7, alignment=TA_CENTER, textColor=C['navy'])
    elements.append(Paragraph("Helen B Private School | God's Chosen Vessel", footer))

    doc.build(elements)
    buffer.seek(0)
    filename = f"result_{student.student_id}_{term.academic_year}_{term.name}.pdf"
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    return response


def _grade_from_score(score):
    if score >= 75: return 'A'
    elif score >= 65: return 'B'
    elif score >= 55: return 'C'
    elif score >= 45: return 'D'
    elif score >= 40: return 'E'
    else: return 'F'


@login_required
def fee_receipt_pdf(request, payment_pk):
    """Generate a payment receipt PDF."""
    from finance.models import Payment
    from django.conf import settings

    payment = get_object_or_404(Payment, pk=payment_pk)
    invoice = payment.invoice
    student = invoice.student

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             rightMargin=2*cm, leftMargin=2*cm,
                             topMargin=1.5*cm, bottomMargin=1.5*cm)
    C = get_brand_colors()
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle('T', fontSize=15, alignment=TA_CENTER,
                                  fontName='Helvetica-Bold', textColor=C['navy'])
    sub_style = ParagraphStyle('S', fontSize=10, alignment=TA_CENTER,
                                fontName='Helvetica', textColor=C['red'])
    lbl = ParagraphStyle('L', fontSize=10, fontName='Helvetica-Bold', textColor=C['navy'])
    val = ParagraphStyle('V', fontSize=10, fontName='Helvetica')

    elements.append(Paragraph("HELEN B PRIVATE SCHOOL", title_style))
    elements.append(Paragraph("OFFICIAL FEE RECEIPT", sub_style))
    elements.append(HRFlowable(width="100%", thickness=2, color=C['red']))
    elements.append(Spacer(1, 0.4*cm))

    details = [
        [Paragraph('Receipt No:', lbl), Paragraph(f'RCP-{payment.receipt_number}', val),
         Paragraph('Date:', lbl), Paragraph(str(payment.payment_date), val)],
        [Paragraph('Student Name:', lbl), Paragraph(student.get_full_name(), val),
         Paragraph('Admission No:', lbl), Paragraph(student.admission_number, val)],
        [Paragraph('Class:', lbl), Paragraph(str(student.current_class), val),
         Paragraph('Invoice No:', lbl), Paragraph(f'INV-{invoice.invoice_number}', val)],
        [Paragraph('Fee Type:', lbl), Paragraph(str(invoice.fee_structure.fee_category), val),
         Paragraph('Term:', lbl), Paragraph(str(invoice.fee_structure.term), val)],
    ]

    det_table = Table(details, colWidths=[4*cm, 6*cm, 4*cm, 4*cm])
    det_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C['light_yellow']),
        ('BOX', (0, 0), (-1, -1), 1, C['navy']),
        ('GRID', (0, 0), (-1, -1), 0.5, C['navy']),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(det_table)
    elements.append(Spacer(1, 0.5*cm))

    amount_style = ParagraphStyle('Amt', fontSize=18, alignment=TA_CENTER,
                                   fontName='Helvetica-Bold', textColor=C['navy'],
                                   backColor=C['yellow'], borderPadding=10)
    elements.append(Paragraph(f"AMOUNT PAID: ₦{payment.amount:,.2f}", amount_style))
    elements.append(Spacer(1, 0.3*cm))

    method_style = ParagraphStyle('Meth', fontSize=10, alignment=TA_CENTER, fontName='Helvetica')
    elements.append(Paragraph(f"Payment Method: {payment.get_payment_method_display()}", method_style))
    if payment.reference:
        elements.append(Paragraph(f"Reference: {payment.reference}", method_style))

    elements.append(Spacer(1, 0.4*cm))
    balance_style = ParagraphStyle('Bal', fontSize=10, alignment=TA_CENTER,
                                    fontName='Helvetica-Bold',
                                    textColor=C['red'] if invoice.balance > 0 else C['navy'])
    elements.append(Paragraph(
        f"Balance Remaining: ₦{invoice.balance:,.2f}" if invoice.balance > 0 else "FULLY PAID ✓",
        balance_style
    ))

    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=C['navy']))
    elements.append(Paragraph(
        "This is a computer-generated receipt and is valid without a signature.",
        ParagraphStyle('Note', fontSize=7, alignment=TA_CENTER, textColor=colors.grey)
    ))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="receipt_{payment.receipt_number}.pdf"'
    return response


@login_required
def class_result_report(request, class_pk, term_pk):
    """Summary result sheet for all students in a class."""
    from academics.models import Grade, Term, ClassLevel
    from students.models import StudentProfile

    class_level = get_object_or_404(ClassLevel, pk=class_pk)
    term = get_object_or_404(Term, pk=term_pk)
    students = StudentProfile.objects.filter(current_class=class_level, status='active').order_by('last_name', 'first_name')

    student_summaries = []
    for student in students:
        grades = Grade.objects.filter(student=student, term=term)
        if grades.exists():
            total = sum(float(g.total) for g in grades)
            avg = round(total / grades.count(), 1)
            student_summaries.append({
                'student': student,
                'grades': grades,
                'average': avg,
                'grade': _grade_from_score(avg),
            })

    # Sort by average descending and add position
    student_summaries.sort(key=lambda x: x['average'], reverse=True)
    for i, s in enumerate(student_summaries, 1):
        s['position'] = i

    return render(request, 'reports/class_result.html', {
        'class_level': class_level,
        'term': term,
        'student_summaries': student_summaries,
    })


@login_required
def attendance_report(request, class_pk, term_pk):
    from academics.models import ClassLevel, Term
    from students.models import StudentProfile, Attendance

    class_level = get_object_or_404(ClassLevel, pk=class_pk)
    term = get_object_or_404(Term, pk=term_pk)
    students = StudentProfile.objects.filter(current_class=class_level, status='active')

    report_data = []
    for student in students:
        att = Attendance.objects.filter(student=student, term=term)
        total = att.count()
        present = att.filter(status='present').count()
        absent = att.filter(status='absent').count()
        late = att.filter(status='late').count()
        pct = round((present / total * 100) if total else 0, 1)
        report_data.append({
            'student': student,
            'total': total,
            'present': present,
            'absent': absent,
            'late': late,
            'percentage': pct,
        })

    return render(request, 'reports/attendance_report.html', {
        'class_level': class_level,
        'term': term,
        'report_data': report_data,
    })
