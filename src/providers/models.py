from django.db import models
from django.db.models import CharField, EmailField, BooleanField, DateTimeField


# Create your models here.
class Professional(models.Model):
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

    def __str__(self):
        return f"Nome do usuário {self.social_name} e profissão {self.profession}"

    class Meta:
        ordering = ["social_name"]
        db_table = "professionals"
