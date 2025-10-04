from django.apps import AppCompatActivity, AppConfig
from django.db.models.signals import post_migrate



class EventsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "events"

    def ready(self):
        from .signals import create_roles  # noqa
