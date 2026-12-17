from rest_framework import viewsets
from .models import Professional
from .serializers import ProfessionalSerializer

# Create your views here.

class ProfessionalViewSet(viewsets.ModelViewSet):
    queryset = Professional.objects.all()
    serializer_class = ProfessionalSerializer
