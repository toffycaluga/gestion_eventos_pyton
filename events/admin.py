from django.contrib import admin
from .models import Event, EventRegistration

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "start_at", "end_at", "is_private", "owner")
    list_filter = ("is_private", "start_at")
    search_fields = ("title", "description", "owner__username")

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ("event", "user", "registered_at")
    search_fields = ("event__title", "user__username")
