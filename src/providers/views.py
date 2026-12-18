from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.response import Response

from .models import Professional
from .serializers import ProfessionalSerializer

# Create your views here.


class ProfessionalViewSet(viewsets.ModelViewSet):
    """Disponibiliza operações CRUD autenticadas para profissionais."""

    queryset = Professional.objects.all()
    serializer_class = ProfessionalSerializer

    def destroy(self, request, *args, **kwargs):
        """Exclui o profissional; retorna 400 se protegido ou 204 após exclusão."""
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {
                    "detail": (
                        "Não é possível excluir um profissional com consultas vinculadas."
                        "Desative o profissional (is_active=False) para manter o histórico."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
