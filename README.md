# Proyecto: Gorras (Django)

Este proyecto es un sistema de información simple en Django para gestionar "gorras". Incluye:

- Página de inicio y nosotros.
- Registro e inicio de sesión usando correo como usuario.
- Dashboard con mensaje de bienvenida.
- CRUD (Crear, Leer, Actualizar, Eliminar) para gorras.

Requisitos
- Python 3.8+
- Virtualenv recomendado

Instalación y ejecución (PowerShell / Windows):

```powershell
# Crear y activar virtualenv (opcional pero recomendado)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r "requirements.txt"

# Crear migraciones y aplicar
python manage.py makemigrations
python manage.py migrate

# Crear usuario admin (opcional)
python manage.py createsuperuser

# Ejecutar servidor de desarrollo
python manage.py runserver
```

Después abre http://127.0.0.1:8000/ en tu navegador.

Notas
- El sistema usa SQLite por defecto.
- En registro, el correo se guarda también en `username` para simplificar el login por correo.
