from django.urls import path
from .views import RegistrationAPIView, ObtainAuthTokenAPIView
from rest_framework.authtoken import views as drf_views

urlpatterns = [
    path('register/', RegistrationAPIView.as_view(), name='register'),
    path('login/', ObtainAuthTokenAPIView.as_view(), name='login'),
    path('login-standard/', drf_views.obtain_auth_token, name='apitokenauth'),
]
