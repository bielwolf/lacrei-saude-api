from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from .models import Appointment
from .serializers import AppointmentSerializer

# Create your views here.


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        queryset = Appointment.objects.all()

        professional_id = self.request.query_params.get("professional")

        if professional_id is not None:
            try:
                parsed_id = int(professional_id)

                queryset = queryset.filter(professional_id=parsed_id)
            except ValueError as err:
                raise ValidationError from err({"professional": "Deve ser um ID númerico"})

        return queryset
