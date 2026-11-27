from django.conf import settings


def school_context(request):
    """Inject school-wide settings into every template."""
    return {
        'SCHOOL_NAME': settings.SCHOOL_NAME,
        'SCHOOL_SHORT_NAME': settings.SCHOOL_SHORT_NAME,
        'SCHOOL_MOTTO': settings.SCHOOL_MOTTO,
        'SCHOOL_ADDRESS': settings.SCHOOL_ADDRESS,
        'SCHOOL_PHONE': settings.SCHOOL_PHONE,
        'SCHOOL_EMAIL': settings.SCHOOL_EMAIL,
    }
