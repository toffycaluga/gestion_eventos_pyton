from django.apps import AppConfig

class EventsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "events"

    def ready(self):
        # Asegura que se registren los receivers del archivo signals.py
        from . import signals  # noqa: F401
