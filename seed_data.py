"""Seed initial school data: academic year, terms, classes, subjects, fee categories."""
import os
import sys
os.environ['DJANGO_SETTINGS_MODULE'] = 'helenb_school.settings'
import django
django.setup()

import datetime
from accounts.models import User
from academics.models import AcademicYear, Term, ClassLevel, Subject
from finance.models import FeeCategory
from staff.models import Department
from communication.models import Announcement

quiet = '-q' in sys.argv

def log(msg):
    if not quiet:
        print(msg)

# ── Academic Year ──
year, created = AcademicYear.objects.get_or_create(
    name='2025/2026',
    defaults={
        'start_date': datetime.date(2025, 9, 1),
        'end_date': datetime.date(2026, 7, 31),
        'is_current': True,
    }
)
log(f"  Academic Year: {year.name} {'(created)' if created else '(exists)'}")

# ── Terms ──
terms_data = [
    ('1st', 'First Term', datetime.date(2025, 9, 8), datetime.date(2025, 12, 19), True),
    ('2nd', 'Second Term', datetime.date(2026, 1, 12), datetime.date(2026, 4, 10), False),
    ('3rd', 'Third Term', datetime.date(2026, 5, 4), datetime.date(2026, 7, 24), False),
]
for name, label, start, end, is_current in terms_data:
    term, created = Term.objects.get_or_create(
        academic_year=year, name=name,
        defaults={'start_date': start, 'end_date': end, 'is_current': is_current}
    )
    print(f"  Term: {label} {'(created)' if created else '(exists)'}")

# ── Class Levels ──
classes_data = [
    # Nursery section
    ('Nursery 1', ClassLevel.NURSERY, 1),
    ('Nursery 2', ClassLevel.NURSERY, 2),
    ('Nursery 3', ClassLevel.NURSERY, 3),
    # Primary section
    ('Primary 1', ClassLevel.PRIMARY, 1),
    ('Primary 2', ClassLevel.PRIMARY, 2),
    ('Primary 3', ClassLevel.PRIMARY, 3),
    ('Primary 4', ClassLevel.PRIMARY, 4),
    ('Primary 5', ClassLevel.PRIMARY, 5),
    ('Primary 6', ClassLevel.PRIMARY, 6),
    # Secondary section
    ('JSS 1', ClassLevel.SECONDARY, 1),
    ('JSS 2', ClassLevel.SECONDARY, 2),
    ('JSS 3', ClassLevel.SECONDARY, 3),
    ('SSS 1', ClassLevel.SECONDARY, 4),
    ('SSS 2', ClassLevel.SECONDARY, 5),
    ('SSS 3', ClassLevel.SECONDARY, 6),
]
for name, section, order in classes_data:
    cls, created = ClassLevel.objects.get_or_create(
        name=name, section=section,
        defaults={'order': order}
    )
    print(f"  Class: {cls.name} {'(created)' if created else '(exists)'}")

# ── Subjects ──
subjects_data = [
    ('English Language', 'ENG'),
    ('Mathematics', 'MATH'),
    ('Basic Science', 'BSC'),
    ('Social Studies', 'SST'),
    ('Civic Education', 'CIV'),
    ('Computer Studies', 'ICT'),
    ('Agricultural Science', 'AGR'),
    ('Christian Religious Studies', 'CRS'),
    ('French', 'FRE'),
    ('Verbal Reasoning', 'VR'),
    ('Quantitative Reasoning', 'QR'),
    ('Handwriting', 'HW'),
    ('Physical & Health Education', 'PHE'),
    ('Creative Arts', 'ART'),
    ('Music', 'MUS'),
    ('Home Economics', 'HEC'),
    ('Physics', 'PHY'),
    ('Chemistry', 'CHE'),
    ('Biology', 'BIO'),
    ('Geography', 'GEO'),
    ('Economics', 'ECO'),
    ('Government', 'GOV'),
    ('Literature in English', 'LIT'),
    ('Further Mathematics', 'FMATH'),
]
for name, code in subjects_data:
    subj, created = Subject.objects.get_or_create(
        code=code,
        defaults={'name': name, 'is_active': True}
    )
    print(f"  Subject: {subj.name} ({subj.code}) {'(created)' if created else '(exists)'}")

# ── Departments ──
departments = ['Sciences', 'Arts & Humanities', 'Languages', 'Mathematics', 'Social Sciences', 'Administration', 'Early Years']
for name in departments:
    dept, created = Department.objects.get_or_create(name=name)
    print(f"  Department: {dept.name} {'(created)' if created else '(exists)'}")

# ── Fee Categories ──
fee_cats = [
    ('Tuition Fee', True, 'Per term tuition'),
    ('PTA Levy', True, 'Parent Teacher Association annual levy'),
    ('Sports Fee', False, 'Sports and physical education activities'),
    ('Library Fee', False, 'Library maintenance and books'),
    ('ICT Fee', False, 'Computer lab and internet access'),
    ('Excursion Fee', False, 'Field trips and excursions'),
    ('Examination Fee', True, 'Termly examination costs'),
    ('Boarding Fee', False, 'For boarding students only'),
    ('Uniform Fee', False, 'School uniform and sportswear'),
    ('Medical Fee', False, 'Basic healthcare and first aid'),
]
for name, mandatory, desc in fee_cats:
    fc, created = FeeCategory.objects.get_or_create(
        name=name,
        defaults={'is_mandatory': mandatory, 'description': desc}
    )
    print(f"  Fee Category: {fc.name} {'(created)' if created else '(exists)'}")

# ── Welcome Announcement ──
admin_user = User.objects.filter(is_superuser=True).first()
Announcement.objects.get_or_create(
    title='Welcome to Helen B Private School Management System',
    defaults={
        'content': 'Welcome to the official school management system for Helen B Private School. This platform allows administrators, teachers, students, and parents to manage all school activities efficiently. Please contact the school office if you need account assistance.',
        'audience': 'all',
        'priority': 'normal',
        'is_published': True,
    }
)
log("  Welcome announcement: created")

log("\n✓ Seed data complete!")
log(f"  Total Classes: {ClassLevel.objects.count()}")
log(f"  Total Subjects: {Subject.objects.count()}")
log(f"  Total Fee Categories: {FeeCategory.objects.count()}")
log(f"  Total Departments: {Department.objects.count()}")
