"""hgcrm URL Configuration"""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include

# NOTE: Django's admin is intentionally NOT enabled. It has no use case here and
# its own login bypasses the mandatory TOTP 2FA gate, so the route is removed and
# 'django.contrib.admin' is left out of INSTALLED_APPS.
urlpatterns = [
    path('masterdata/', include('masterdata.urls')),
    path('__reload__/', include('django_browser_reload.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + [
    path('', include('core.urls')),
]
