from django.core.management.base import BaseCommand
from gorras.models import Gorra
import os
import base64
from django.conf import settings
import random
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
    help = 'Crea muchas gorras de ejemplo (por defecto 20). Usa los SVGs en static/img/ si existen.'

    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=20, help='Número de gorras a crear')

    def handle(self, *args, **options):
        count = options.get('count', 20)
        sample_images = ['img/gorra1.svg', 'img/gorra2.svg', 'img/gorra3.svg']
        brands = [
            'Nike', 'Adidas', 'New Era', 'Puma', 'Vans', 'Supreme', 'Reebok', 'Under Armour',
            'Mitchell & Ness', 'Brixton', 'Patagonia', 'The North Face', 'Carhartt', 'Stussy',
            'HUF', 'Obey', 'DC', 'Quiksilver', 'Billabong', 'Hurley'
        ]
        models = ['Classic', 'Snapback', 'Trucker', '5-Panel', 'Dad Cap', 'Bucket', 'Performance']
        created = 0
        for i in range(1, count + 1):
            brand = random.choice(brands)
            model = random.choice(models)
            nombre = f'{brand} {model} {i}'
            descripcion = f'Gorra {model} de la marca {brand}. Demo número {i}.'
            precio = round(random.uniform(8.0, 35.0), 2)
            stock = random.randint(0, 30)
            img_choice = random.choice(sample_images)

            defaults = {
                'descripcion': descripcion,
                'precio': precio,
                'stock': stock,
                'imagen_url': img_choice,
            }

            # intentar cargar archivo estático y codificar en base64
            try:
                found = finders.find(img_choice)
                static_path = None
                if found:
                    static_path = found
                else:
                    candidate = os.path.join(settings.BASE_DIR, 'static', img_choice)
                    if os.path.exists(candidate):
                        static_path = candidate

                if static_path and os.path.exists(static_path):
                    with open(static_path, 'rb') as f:
                        data = f.read()
                    defaults['imagen_blob'] = base64.b64encode(data).decode('ascii')
                    _, ext = os.path.splitext(img_choice)
                    defaults['imagen_mime'] = MIME_BY_EXT.get(ext.lower(), 'application/octet-stream')
            except Exception as exc:
                # mostrar advertencia pequeña para debugging, pero no detener la creación
                print(f"Advertencia: no se pudo leer imagen '{img_choice}': {exc}")

            g, created_flag = Gorra.objects.get_or_create(nombre=nombre, defaults=defaults)
            if created_flag:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Gorras creadas: {created} (de {count} solicitadas)'))
