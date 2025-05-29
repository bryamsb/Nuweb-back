from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.users.api.views.authentication import RegisterUserAPIView, LoginAPIView
from apps.users.api.views.user_management import UserViewSet

router = DefaultRouter()
router.register(r'', UserViewSet, basename='user')
urlpatterns = [
    path('register/', RegisterUserAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    #path('', UserListAPIView.as_view(), name='user-list'),
]

urlpatterns += router.urls
