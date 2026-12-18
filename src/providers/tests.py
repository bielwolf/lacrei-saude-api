from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from appointments.models import Appointment

from .models import Professional


class ProviderAPITest(APITestCase):
    """Testa autenticação, validação e operações da API de profissionais."""

    def setUp(self):
        """Cria usuário autenticado e payload base de profissional ativo."""
        User = get_user_model()
        self.user = User.objects.create_user(username="teste_user", password="senha_forte123")

        self.client.force_authenticate(user=self.user)

        self.active_professional = {
            "social_name": "Dra. Helena Costa",
            "profession": "Psicóloga",
            "specialty": "Psicologia Clínica",
            "registration_number": "CRP 06/123456",
            "email": "helena.costa@exemplo.com",
            "phone": "11 987654321",
            "address": "Av. Paulista, 1000 - Bela Vista, São Paulo - SP",
            "is_active": True,
        }

    def test_acesso_sem_autenticacao_retorna_401(self):
        """Confirma que uma listagem sem autenticação retorna HTTP 401."""
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/professionals/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_acesso_com_autenticacao_retorna_200(self):
        """Confirma que um token válido permite listar profissionais com HTTP 200."""

        token = Token.objects.create(user=self.user)
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        response = self.client.get("/api/professionals/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_criacao_valida_normalizacao_email_social_name(self):
        """Verifica criação HTTP 201 e normalização do nome social e e-mail."""
        payload = self.active_professional.copy()

        payload["social_name"] = " Dra. Helena Costa "
        payload["email"] = "HELENA.COSTA@EXEMPLO.COM"

        response = self.client.post("/api/professionals/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertEqual(response.data["social_name"], "Dra. Helena Costa")
        self.assertEqual(response.data["email"], "helena.costa@exemplo.com")

        professional = Professional.objects.get(id=response.data["id"])
        self.assertEqual(professional.social_name, "Dra. Helena Costa")
        self.assertEqual(professional.email, "helena.costa@exemplo.com")

    def test_social_name_em_branco(self):
        """Confirma que nome social composto apenas por espaços retorna HTTP 400."""
        payload = self.active_professional.copy()

        payload["social_name"] = "  "

        response = self.client.post("/api/professionals/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("social_name", response.data)

    def test_cadastro_inativo(self):
        """Confirma que não se pode criar um profissional já inativo."""
        payload = self.active_professional.copy()

        payload["is_active"] = False

        response = self.client.post("/api/professionals/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("is_active", response.data)

    def test_normalizacao_dos_outros_campos(self):
        """Verifica a remoção de espaços externos dos demais campos textuais."""
        payload = self.active_professional.copy()

        payload["specialty"] = " Psicologia Clínica "
        payload["phone"] = " 11 987654321 "
        payload["address"] = " Av. Paulista, 1000 - Bela Vista, São Paulo - SP "

        response = self.client.post("/api/professionals/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        professional = Professional.objects.get(id=response.data["id"])

        self.assertEqual(professional.specialty, "Psicologia Clínica")
        self.assertEqual(professional.phone, "11 987654321")
        self.assertEqual(professional.address, "Av. Paulista, 1000 - Bela Vista, São Paulo - SP")

    def test_desativacao_apos_cadastro(self):
        """Confirma que um profissional existente pode ser desativado via PATCH."""
        self.professional = Professional.objects.create(
            social_name="Dr. Rafael Oliveira",
            profession="Fisioterapeuta",
            specialty="Ortopedia e Traumatologia",
            registration_number="CREFITO-3 234567-F",
            email="rafael.oliveira@exemplo.com",
            phone="11 976543210",
            address="Rua Vergueiro, 1500 - Vila Mariana, São Paulo - SP",
            is_active=True,
        )

        payload = {"is_active": False}
        response = self.client.patch(
            f"/api/professionals/{self.professional.id}/", payload, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["is_active"])

        self.professional.refresh_from_db()
        self.assertFalse(self.professional.is_active)

    def test_delete_com_consulta_vinculada(self):
        """Confirma que consultas vinculadas impedem exclusão e retornam HTTP 400."""
        self.professional = Professional.objects.create(
            social_name="Dr. Rafael Oliveira",
            profession="Fisioterapeuta",
            specialty="Ortopedia e Traumatologia",
            registration_number="CREFITO-3 234567-F",
            email="rafael.oliveira@exemplo.com",
            phone="11 976543210",
            address="Rua Vergueiro, 1500 - Vila Mariana, São Paulo - SP",
            is_active=True,
        )

        Appointment.objects.create(
            professional=self.professional,
            patient_name="Carlos Eduardo Santos",
            email="carlos.santos@exemplo.com",
            phone="11 988887777",
            scheduled_at=timezone.now() + timedelta(days=1),
            status=Appointment.Status.SCHEDULED,
            notes="Primeira consulta de avaliação.",
        )

        response = self.client.delete(f"/api/professionals/{self.professional.id}/")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertTrue(Professional.objects.filter(id=self.professional.id).exists())
        self.assertIn("detail", str(response.data).lower())

    def test_delete_sem_consulta_vinculada(self):
        """Confirma que excluir profissional sem consultas retorna HTTP 204."""
        self.professional = Professional.objects.create(
            social_name="Dr. Rafael Oliveira",
            profession="Fisioterapeuta",
            specialty="Ortopedia e Traumatologia",
            registration_number="CREFITO-3 234567-F",
            email="rafael.oliveira@exemplo.com",
            phone="11 976543210",
            address="Rua Vergueiro, 1500 - Vila Mariana, São Paulo - SP",
            is_active=True,
        )

        response = self.client.delete(f"/api/professionals/{self.professional.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        professional = Professional.objects.filter(id=self.professional.id)

        self.assertFalse(professional.exists())
