# BookingFlow API · Gestión de Salas y Reservas

API RESTful construida con **Django**, **Django REST Framework**, **JWT (`SimpleJWT`)** y documentación automática **OpenAPI / Swagger (`drf-spectacular`)**.

## Características principales

- **Autenticación JWT:** `POST /api/auth/token/` y `POST /api/auth/token/refresh/`.
- **Prevención de solapamientos:** validación en base de datos para impedir reservas simultáneas en una misma sala.
- **Control de permisos:** lectura pública de salas, creación/edición restringida a administradores, y cancelación limitada al propietario de la reserva o administrador.
- **Documentación interactiva:** disponible en `/api/docs/` (Swagger UI) y `/api/schema/`.
- **Contenerización:** `Dockerfile` y `docker-compose.yml` listos para PostgreSQL + Gunicorn.

## Endpoints principales

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `POST` | `/api/auth/token/` | Obtener par de tokens JWT |
| `GET` | `/api/rooms/` | Listar salas disponibles |
| `POST` | `/api/rooms/` | Crear sala (solo admin) |
| `GET` | `/api/bookings/` | Listar reservas (filtrable por `?room=id`) |
| `POST` | `/api/bookings/` | Crear reserva validando solapamientos |
| `POST` | `/api/bookings/{id}/cancel/` | Cancelar reserva (propietario o admin) |

## Ejecución local y tests

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py test
python manage.py runserver
```
