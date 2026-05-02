# simulations/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SimulationViewSet, WeatherView

router = DefaultRouter()
router.register(r"simulations", SimulationViewSet, basename="simulation")

urlpatterns = [
    path("", include(router.urls)),
    path("weather/", WeatherView.as_view(), name="weather"),
]