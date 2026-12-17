from rest_framework import serializers
from .models import Professional


class ProfessionalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Professional
        fields = [
            "id",
            "social_name",
            "full_name",
            "profession",
            "specialty",
            "registration_number",
            "email",
            "phone",
            "address",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_social_name(self, social_name: str) -> str:
        cleaned = social_name.strip()
        if not cleaned:
            raise serializers.ValidationError("O nome social não pode ficar em branco")
        return cleaned

    def validate_is_active(self, is_active: bool) -> bool:
        if self.instance is None and not is_active:
            raise serializers.ValidationError(
                "Um profissional não pode ser cadastrado como inativo."
            )

        return is_active

    def validate_email(self, email: str) -> str:
        if not email:
            return email
        return email.strip().lower()

    def validate(self, attrs):
        text_fields = (
            "full_name",
            "profession",
            "specialty",
            "registration_number",
            "phone",
            "address",
        )

        for field in text_fields:
            if field in attrs and isinstance(attrs[field], str):
                attrs[field] = attrs[field].strip()
                return attrs
