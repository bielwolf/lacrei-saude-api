from rest_framework import viewsets, status
from django.db.models.deletion import ProtectedError
from rest_framework.response import Response


from .models import Professional
from .serializers import ProfessionalSerializer

# Create your views here.


class ProfessionalViewSet(viewsets.ModelViewSet):
    queryset = Professional.objects.all()
    serializer_class = ProfessionalSerializer

    def destroy(self, request, *args, **kwargs):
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
