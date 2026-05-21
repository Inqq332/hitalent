from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import health_check, DepartmentViewSet

router = DefaultRouter()
router.register(r'departments', DepartmentViewSet, basename='department')

urlpatterns = [
    path('health/', health_check, name='health_check'),
    path('', include(router.urls)),
]
