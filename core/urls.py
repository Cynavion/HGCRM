from django.urls import path, re_path

from . import views

urlpatterns = [
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('otp/', views.OTPView.as_view(), name='otp'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('company/select/<int:pk>/', views.SetCompanyView.as_view(), name='set_company'),

    re_path('', views.MainInterfaceView.as_view(), name='home'),
]
