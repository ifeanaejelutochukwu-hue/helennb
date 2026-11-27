from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Public landing page
    path('', views.landing_page, name='landing'),

    # Dashboard (requires login)
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard_direct, name='teacher_dashboard'),
    path('dashboard/student/', views.student_dashboard_direct, name='student_dashboard'),
    path('dashboard/parent/', views.parent_dashboard_direct, name='parent_dashboard'),
    path('dashboard/accountant/', views.accountant_dashboard_direct, name='accountant_dashboard'),

    path('accounts/', include('accounts.urls')),
    path('students/', include('students.urls')),
    path('staff/', include('staff.urls')),
    path('academics/', include('academics.urls')),
    path('finance/', include('finance.urls')),
    path('communication/', include('communication.urls')),
    path('reports/', include('reports.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error pages
handler404 = 'helenb_school.views.error_404'
handler500 = 'helenb_school.views.error_500'
