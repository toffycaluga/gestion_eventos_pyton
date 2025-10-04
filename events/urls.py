from django.urls import path
from . import views

app_name = "events"

urlpatterns = [
    path("", views.EventListView.as_view(), name="list"),
    path("<int:pk>/", views.EventDetailView.as_view(), name="detail"),
    path("new/", views.EventCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.EventUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.EventDeleteView.as_view(), name="delete"),
    path("<int:pk>/register/", views.EventRegisterView.as_view(), name="register"),
    path("<int:pk>/unregister/", views.EventUnregisterView.as_view(), name="unregister"),

]
