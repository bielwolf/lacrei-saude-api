from django.db import models


class Professional(models.Model):
    """Armazena o cadastro; número de registro e e-mail devem ser únicos."""

    social_name = models.CharField(max_length=150)
    full_name = models.CharField(max_length=200, blank=True)
    profession = models.CharField(max_length=255)
    specialty = models.CharField(max_length=255)
    registration_number = models.CharField(max_length=200, unique=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Define a ordenação padrão e o nome da tabela de profissionais."""

        ordering = ["social_name"]
        db_table = "professionals"

    def __str__(self):
        """Retorna o nome social e a profissão para identificar o registro."""
        return f"Nome do usuário {self.social_name} e profissão {self.profession}"
