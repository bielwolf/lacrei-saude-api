"""Registra as rotas de listagem, detalhe e operações de consultas."""

from rest_framework.routers import DefaultRouter

from .views import AppointmentViewSet

router = DefaultRouter()

router.register("appointments", AppointmentViewSet, basename="appointment")

urlpatterns = router.urls
