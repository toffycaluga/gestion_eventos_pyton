from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL

class Event(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    is_private = models.BooleanField(default=False)

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owned_events")
    attendees = models.ManyToManyField(User, through="EventRegistration", related_name="events")

    class Meta:
        permissions = [
            # Opcional: permisos extra si quieres
            # ("publish_event", "Puede publicar evento"),
        ]
        ordering = ["start_at"]

    def __str__(self):
        return self.title

class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "user")
        verbose_name = "Registro de evento"
        verbose_name_plural = "Registros de evento"
