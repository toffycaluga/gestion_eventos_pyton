# events/views.py
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.generic.edit import FormView

from .models import Event, EventRegistration
from .forms import EventForm


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "home.html"


class EventListView(LoginRequiredMixin, ListView):
    model = Event
    template_name = "events/event_list.html"
    context_object_name = "events"

    def get_queryset(self):
        qs = Event.objects.all()
        user = self.request.user

        if user.groups.filter(name="Administradores").exists():
            return qs

        # Organizadores: ven todos los suyos + públicos
        if user.groups.filter(name="Organizadores").exists():
            return (qs.filter(is_private=False) | qs.filter(owner=user)).distinct()

        # Asistentes: públicos + privados donde esté inscrito
        registered_ids = EventRegistration.objects.filter(
            user=user
        ).values_list("event_id", flat=True)

        return (qs.filter(is_private=False) | qs.filter(id__in=registered_ids)).distinct()


class EventDetailView(LoginRequiredMixin, DetailView):
    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        user = request.user
        if obj.is_private:
            can_view = (
                user.groups.filter(name="Administradores").exists()
                or obj.owner_id == user.id
                or EventRegistration.objects.filter(event=obj, user=user).exists()
            )
            if not can_view:
                messages.error(request, "Acceso denegado: no tienes permisos para ver este evento privado.")
                return redirect("access_denied")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_registered"] = EventRegistration.objects.filter(
            event=self.object, user=self.request.user
        ).exists()
        return ctx


class OrganizerOrAdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_authenticated and (
            u.groups.filter(name="Administradores").exists()
            or u.groups.filter(name="Organizadores").exists()
        )

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permisos para esta acción.")
        return redirect("access_denied")


class EventCreateView(LoginRequiredMixin, PermissionRequiredMixin, OrganizerOrAdminRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = "events/event_form.html"
    permission_required = "events.add_event"
    success_url = reverse_lazy("events:list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, "Evento creado correctamente.")
        return super().form_valid(form)


class EventEditOwnerRequiredMixin(UserPassesTestMixin):
    """Admins pueden editar cualquiera. Organizadores solo los que poseen."""
    def test_func(self):
        obj = get_object_or_404(Event, pk=self.kwargs["pk"])
        u = self.request.user
        if u.groups.filter(name="Administradores").exists():
            return True
        if u.groups.filter(name="Organizadores").exists() and obj.owner_id == u.id:
            return True
        return False

    def handle_no_permission(self):
        messages.error(self.request, "No puedes editar este evento.")
        return redirect("access_denied")


class EventUpdateView(LoginRequiredMixin, PermissionRequiredMixin, OrganizerOrAdminRequiredMixin, EventEditOwnerRequiredMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = "events/event_form.html"
    permission_required = "events.change_event"
    success_url = reverse_lazy("events:list")

    def form_valid(self, form):
        messages.success(self.request, "Evento actualizado correctamente.")
        return super().form_valid(form)


class AdminOnlyDeleteMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.groups.filter(name="Administradores").exists()

    def handle_no_permission(self):
        messages.error(self.request, "Solo un administrador puede eliminar eventos.")
        return redirect("access_denied")


class EventDeleteView(LoginRequiredMixin, PermissionRequiredMixin, AdminOnlyDeleteMixin, DeleteView):
    model = Event
    template_name = "events/event_confirm_delete.html"
    permission_required = "events.delete_event"
    success_url = reverse_lazy("events:list")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Evento eliminado.")
        return super().delete(request, *args, **kwargs)


class AccessDeniedView(LoginRequiredMixin, TemplateView):
    template_name = "access_denied.html"


class EventRegisterView(LoginRequiredMixin, View):
    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)

        # Reglas de visibilidad para privados:
        if event.is_private and not (
            request.user.groups.filter(name="Administradores").exists()
            or event.owner_id == request.user.id
        ):
            messages.error(request, "No puedes registrarte a un evento privado sin invitación.")
            return redirect("access_denied")

        already = EventRegistration.objects.filter(event=event, user=request.user).exists()
        if already:
            messages.info(request, "Ya estabas registrado en este evento.")
        else:
            EventRegistration.objects.create(event=event, user=request.user)
            messages.success(request, "¡Registro exitoso! Estás inscrito en este evento.")
        return redirect("events:detail", pk=pk)


class EventUnregisterView(LoginRequiredMixin, View):
    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)

        # Opcional: impedir desregistrarse si eres el dueño (organizador)
        if event.owner_id == request.user.id:
            messages.error(request, "Eres el dueño del evento, no puedes desinscribirte.")
            return redirect("events:detail", pk=pk)

        qs = EventRegistration.objects.filter(event=event, user=request.user)
        if qs.exists():
            qs.delete()
            messages.success(request, "Tu registro fue cancelado.")
        else:
            messages.info(request, "No estabas registrado en este evento.")
        return redirect("events:detail", pk=pk)


class RegisterView(FormView):
    """Registro de usuarios (crear cuenta) con UserCreationForm."""
    template_name = "registration/register.html"
    form_class = UserCreationForm
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        user = form.save()
        # Añadir al grupo Asistentes por defecto (si existe)
        try:
            asistentes = Group.objects.get(name="Asistentes")
            user.groups.add(asistentes)
        except Group.DoesNotExist:
            pass
        messages.success(self.request, "Cuenta creada correctamente. Ahora puedes iniciar sesión.")
        return super().form_valid(form)
