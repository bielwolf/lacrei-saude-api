from django.apps import AppConfig


class AppointmentsConfig(AppConfig):
    """Configura a aplicação Django de consultas."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "appointments"
