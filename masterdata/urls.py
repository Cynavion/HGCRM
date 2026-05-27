from django.urls import path, re_path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    re_path(r'^firmenstamm/(?:(?P<action>[a-zA-Z]+)/)?(?:(?P<pk>[0-9]+)/)?$', views.CompanyMasterAdminView.as_view(), name='firmenstamm'),
    re_path(r'^user/(?:(?P<action>[a-zA-Z]+)/)?(?:(?P<pk>[0-9]+)/)?$', views.UserAdminView.as_view(), name='user'),
    re_path(r'^group/(?:(?P<action>[a-zA-Z]+)/)?(?:(?P<pk>[0-9]+)/)?$', views.GroupAdminView.as_view(), name='group'),
    path('', RedirectView.as_view(url='firmenstamm/', permanent=False)),
]
