from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Event

@receiver(post_migrate)
def create_roles(sender, **kwargs):
    if sender.label != "events":
        return

    content_type = ContentType.objects.get_for_model(Event)
    add_event = Permission.objects.get(codename="add_event", content_type=content_type)
    change_event = Permission.objects.get(codename="change_event", content_type=content_type)
    delete_event = Permission.objects.get(codename="delete_event", content_type=content_type)
    view_event = Permission.objects.get(codename="view_event", content_type=content_type)

    admins, _ = Group.objects.get_or_create(name="Administradores")
    organizers, _ = Group.objects.get_or_create(name="Organizadores")
    attendees, _ = Group.objects.get_or_create(name="Asistentes")

    # Administradores: todo
    admins.permissions.set([add_event, change_event, delete_event, view_event])

    # Organizadores: crear y editar (no borrar)
    organizers.permissions.set([add_event, change_event, view_event])

    # Asistentes: solo ver
    attendees.permissions.set([view_event])
