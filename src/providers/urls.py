"""Registra as rotas de listagem, detalhe e operações de profissionais."""

from rest_framework.routers import DefaultRouter

from .views import ProfessionalViewSet

router = DefaultRouter()

router.register("professionals", ProfessionalViewSet, basename="professional")

urlpatterns = router.urls
