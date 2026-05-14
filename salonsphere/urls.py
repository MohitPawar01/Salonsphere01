"""SalonSphere root URL configuration."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('salons.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Customize admin branding
admin.site.site_header  = '💈 SalonSphere Admin'
admin.site.site_title   = 'SalonSphere'
admin.site.index_title  = 'Platform Management'
