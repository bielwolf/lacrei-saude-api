from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from providers.models import Professional

from .models import Appointment


class AppointmentAPITest(APITestCase):
    """Testa autenticação, validação, criação e filtro de consultas."""

    def setUp(self):
        """Cria usuário autenticado, profissionais de teste e dados base."""
        User = get_user_model()
        self.user = User.objects.create_user(username="teste_user", password="senha_forte123")

        self.client.force_authenticate(user=self.user)

        self.active_professional = Professional.objects.create(
            social_name="Teste3",
            profession="Testepro",
            specialty="Testespe",
            registration_number="9999",
            email="emailteste@gmail.com",
            phone="99 88888888",
            address="localizacao teste",
            is_active=True,
        )

        self.other_active_professional = Professional.objects.create(
            social_name="Teste5",
            profession="Testepro3",
            specialty="Testespe3",
            registration_number="9997",
            email="emailteste3@gmail.com",
            phone="99 88888887",
            address="localizacao teste 2",
            is_active=True,
        )

        self.inactive_professional = Professional.objects.create(
            social_name="Teste4",
            profession="Testepro2",
            specialty="Testespe2",
            registration_number="9998",
            email="emailteste2@gmail.com",
            phone="99 88888889",
            address="localizacao teste",
            is_active=False,
        )

        self.appointment_data = {
            "patient_name": "TestePaciente",
            "email": "testepaciente@gmail.com",
            "phone": "99 898989899",
            "status": "scheduled",
            "scheduled_at": "2026-12-22T10:30:00-03:00",
        }

    def test_nao_pode_agendar_com_profissional_inativo(self):
        """Confirma que profissional inativo causa HTTP 400 sem criar consulta."""
        payload = self.appointment_data.copy()
        payload["professional"] = self.inactive_professional.id
        payload["notes"] = "Tentantiva de agendamento com profissional inativo"

        response = self.client.post("/api/appointments/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("professional", response.data)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_pode_agendar_com_profissional_ativo(self):
        """Confirma criação HTTP 201 e associação ao profissional ativo."""
        payload = self.appointment_data.copy()
        payload["professional"] = self.active_professional.id
        payload["notes"] = "Agendamento de teste com profissional ativo"

        response = self.client.post("/api/appointments/", payload, format="json")

        appointment = Appointment.objects.get(id=response.data["id"])

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(appointment.professional.id, self.active_professional.id)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_consulta_por_profissionao_com_id(self):
        """Confirma que o filtro retorna apenas consultas do profissional informado."""
        consulta_ativa = Appointment.objects.create(
            professional=self.active_professional,
            patient_name="Paciente 1",
            email="paciente1@gmail.com",
            phone="99 911111111",
            status="scheduled",
            scheduled_at="2026-12-22T10:30:00-03:00",
        )

        Appointment.objects.create(
            professional=self.other_active_professional,
            patient_name="Paciente 2",
            email="paciente2@gmail.com",
            phone="99 922222222",
            status="scheduled",
            scheduled_at="2026-12-22T11:30:00-03:00",
        )

        response = self.client.get(
            "/api/appointments/",
            {"professional": self.active_professional.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], consulta_ativa.id)
        self.assertEqual(
            response.data[0]["professional"],
            self.active_professional.id,
        )

    def test_acesso_sem_autenticacao_retorna_401(self):
        """Confirma que uma listagem sem autenticação retorna HTTP 401."""
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/appointments/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_acesso_com_autenticacao_retorna_200(self):
        """Confirma que um token válido permite listar consultas com HTTP 200."""

        token = Token.objects.create(user=self.user)
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        response = self.client.get("/api/appointments/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filtro_professional_nao_numerico(self):
        """Confirma que um ID não numérico no filtro retorna HTTP 400."""

        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/appointments/", {"professional": "abc"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("professional", response.data)
