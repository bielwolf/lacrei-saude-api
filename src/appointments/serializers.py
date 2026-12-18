from rest_framework import serializers

from providers.models import Professional

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    """Valida e serializa consultas e sua referência ao profissional."""

    class Meta:
        """Declara campos expostos e campos de identificação somente leitura."""

        model = Appointment
        fields = [
            "id",
            "professional",
            "patient_name",
            "email",
            "phone",
            "status",
            "scheduled_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_patient_name(self, patient_name: str) -> str:
        """Remove espaços externos e rejeita nome de paciente vazio."""
        cleaned = patient_name.strip()
        if not cleaned:
            raise serializers.ValidationError("O nome do paciente não pode ficar em branco")
        return cleaned

    def validate_professional(self, professional: Professional) -> Professional:
        """Rejeita consultas vinculadas a profissionais inativos."""
        if not professional.is_active:
            raise serializers.ValidationError(
                "Não é possível agendar uma consulta com um profissional inativo."
            )

        return professional

    def validate_email(self, email: str) -> str:
        """Normaliza o e-mail para minúsculas e sem espaços externos."""
        if not email:
            return email
        return email.strip().lower()

    def validate(self, attrs):
        """Percorre caracteres de ``text_fields`` e normaliza chaves textuais correspondentes."""
        text_fields = "phone"

        for field in text_fields:
            if field in attrs and isinstance(attrs[field], str):
                attrs[field] = attrs[field].strip()
        return attrs
