from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Event

@receiver(post_migrate)
def create_roles(sender, **kwargs):
    # Solo ejecutar cuando las migraciones del app 'events' terminen
    # Para AppsConfig, sender.label debe ser "events"
    if getattr(sender, "label", None) != "events":
        return

    content_type = ContentType.objects.get_for_model(Event)

    # Si aún no existen, esto levantará DoesNotExist.
    # En post_migrate de 'events' ya deberían estar creados.
    add_event = Permission.objects.get(codename="add_event", content_type=content_type)
    change_event = Permission.objects.get(codename="change_event", content_type=content_type)
    delete_event = Permission.objects.get(codename="delete_event", content_type=content_type)
    view_event = Permission.objects.get(codename="view_event", content_type=content_type)

    admins, _ = Group.objects.get_or_create(name="Administradores")
    organizers, _ = Group.objects.get_or_create(name="Organizadores")
    attendees, _ = Group.objects.get_or_create(name="Asistentes")

    admins.permissions.set([add_event, change_event, delete_event, view_event])
    organizers.permissions.set([add_event, change_event, view_event])  # sin delete
    attendees.permissions.set([view_event])
