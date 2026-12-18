from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from .models import Appointment
from .serializers import AppointmentSerializer

# Create your views here.


class AppointmentViewSet(viewsets.ModelViewSet):
    """Disponibiliza operações CRUD autenticadas e filtro por profissional."""

    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        """Filtra por ID numérico em ``professional``; valor inválido gera HTTP 400."""
        queryset = Appointment.objects.all()

        professional_id = self.request.query_params.get("professional")

        if professional_id is not None:
            try:
                parsed_id = int(professional_id)

                queryset = queryset.filter(professional_id=parsed_id)
            except ValueError as err:
                raise ValidationError({"professional": "Deve ser um ID númerico"}) from err

        return queryset
