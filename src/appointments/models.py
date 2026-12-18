from django.db import models


class Appointment(models.Model):
    """Registra consultas ligadas a profissionais por FK 1:N.

    PROTECT impede excluir profissional com consultas vinculadas.
    """

    class Status(models.TextChoices):
        """Opções de situação aceitas para uma consulta."""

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

    class Meta:
        """Define a ordenação padrão e o nome da tabela de consultas."""

        ordering = ["patient_name"]
        db_table = "appointments"

    def __str__(self):
        """Retorna o paciente e o profissional associados à consulta."""
        return f"Nome do paciente {self.patient_name}, vai ser atendido por {self.professional}"
