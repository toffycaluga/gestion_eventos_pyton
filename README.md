# Plataforma de Gestión de Eventos (ABPRO M6_AE5)

**Objetivo:** Implementar autenticación y autorización con el modelo `Auth` de Django para controlar acceso por roles: **Administradores**, **Organizadores** y **Asistentes**.

## Características
- Registro en Admin y login/logout estándar de Django (`/login`, `/logout`).
- CRUD de eventos con restricciones:
  - **Administradores**: crear/editar/eliminar/ver todos los eventos.
  - **Organizadores**: crear, **editar solo los propios**, ver públicos y propios; **no pueden eliminar**.
  - **Asistentes**: ver eventos públicos y privados donde están registrados; **no pueden modificar**.
- Eventos privados visibles solo para dueño, asistentes registrados y administradores.
- Mensajes de error/amigables y vista de `Acceso denegado`.
- Grupos y permisos del modelo creados automáticamente después de migraciones.

## Requisitos
- Python 3.10+
- Django 5.2.x

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # o crea .env como abajo
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```


.env de ejemplo:
```ini
DEBUG=1
SECRET_KEY=dev-secret
```
## Rutas 

- / : Home 
- /login : Iniciar sesión 
- /logout : Cerrar sesión 
- /events/ :listado
- /events/new/ : Crear
- /events/<id>/: Detalle
- /events/<id>/edit/: Eliminar
- /access-denied/ Acceso denegado

## Roles y permisos

Se crean automáticamente (post_migrate):
- **Administradores**: ``add_event``, ``change_event``, ``dele_event``, ``view_event``.
- **Organizadores**: ``add_event``, ``change_event``, ``view_event``
- **Asistentes**: ``view_event``

⌨️ con ❤️ por [Abraham Lillo](https://github.com/toffycaluga)