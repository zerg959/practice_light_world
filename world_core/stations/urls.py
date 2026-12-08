from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StationViewSet, StationConfigViewSet

router = DefaultRouter()
router.register(r'stations', StationViewSet, basename='station')
router.register(r'stations/configs', StationConfigViewSet, basename='station-config')

urlpatterns = [
    path('', include(router.urls)),
]