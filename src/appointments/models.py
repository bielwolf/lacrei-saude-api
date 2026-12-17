from django.db import models
from django.db.models import CharField, EmailField, BooleanField, DateTimeField


# Create your models here.
class Appointment(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Agendado"
        COMPLETED = "completed", "Concluído"
        CANCELLED = "cancelled", "Cancelado"

    professional = models.ForeignKey("providers.Professional", on_delete=models.PROTECT)
    patient_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    scheduled_at = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED,
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Nome do paciente {self.patient_name}, vai ser atendido por {self.professional}"

    class Meta:
        ordering = ["patient_name"]
        db_table = "appointments"
