from django.core.management.base import BaseCommand
from gorras.models import Gorra
import os
import base64
from django.conf import settings
from django.contrib.staticfiles import finders


MIME_BY_EXT = {
    '.svg': 'image/svg+xml',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.webp': 'image/webp',
    '.gif': 'image/gif',
}


class Command(BaseCommand):
    help = 'Popula la base de datos con 3 gorras de ejemplo'

    def handle(self, *args, **options):
        samples = [
            {'nombre': 'Gorra Clásica', 'descripcion': 'Gorra clásica de algodón', 'precio': 12.50, 'stock': 10, 'imagen_url': 'img/gorra1.svg'},
            {'nombre': 'Gorra Snapback', 'descripcion': 'Gorra snapback con logo', 'precio': 18.00, 'stock': 5, 'imagen_url': 'img/gorra2.svg'},
            {'nombre': 'Gorra Trucker', 'descripcion': 'Gorra trucker con malla trasera', 'precio': 15.75, 'stock': 7, 'imagen_url': 'img/gorra3.svg'},
        ]
        created = 0
        for s in samples:
            defaults = {'descripcion': s['descripcion'], 'precio': s['precio'], 'stock': s['stock']}
            if s.get('imagen_url'):
                defaults['imagen_url'] = s['imagen_url']
                # tratar de cargar el archivo estático y almacenar en la DB como base64
                try:
                    # Usar el finder de staticfiles para resolver correctamente la ruta
                    found = finders.find(s['imagen_url'])
                    static_path = None
                    if found:
                        static_path = found
                    else:
                        # Fallback: buscar en <BASE_DIR>/static/
                        candidate = os.path.join(settings.BASE_DIR, 'static', s['imagen_url'])
                        if os.path.exists(candidate):
                            static_path = candidate

                    if static_path and os.path.exists(static_path):
                        with open(static_path, 'rb') as f:
                            data = f.read()
                        defaults['imagen_blob'] = base64.b64encode(data).decode('ascii')
                        _, ext = os.path.splitext(s['imagen_url'])
                        defaults['imagen_mime'] = MIME_BY_EXT.get(ext.lower(), 'application/octet-stream')
                except Exception as exc:
                    # Si falla la carga por cualquier motivo, continuar con imagen_url solamente
                    # Mostrar un pequeño log en stdout para facilitar debugging
                    self.stdout.write(self.style.WARNING(f"No se pudo cargar imagen estática '{s.get('imagen_url')}' : {exc}"))
            g, created_flag = Gorra.objects.get_or_create(nombre=s['nombre'], defaults=defaults)
            if created_flag:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'Gorras creadas: {created}'))