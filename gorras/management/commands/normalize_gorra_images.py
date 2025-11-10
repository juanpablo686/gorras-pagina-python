import os
import re
from django.core.management.base import BaseCommand
from django.conf import settings
from gorras.models import Gorra

PATTERN = re.compile(r'^image(1[1-9]|2\d|3[0-3])\.(svg|png|jpe?g|gif|webp|avif)$', re.IGNORECASE)

class Command(BaseCommand):
    help = 'Asigna a cada gorra una imagen rotatoria entre image11..image33.* y limpia blobs/urls ajenas.'

    def handle(self, *args, **options):
        media_dir = os.path.join(settings.MEDIA_ROOT, 'gorras')
        if not os.path.isdir(media_dir):
            self.stdout.write(self.style.ERROR('No existe media/gorras'))
            return

        # recolectar imágenes válidas (preferir sin sufijo -1 etc.)
        files = []
        primary = {}
        for f in os.listdir(media_dir):
            if PATTERN.match(f):
                base = re.sub(r'-\d+(?=\.)', '', f)  # normalizar nombre base (image11-1.webp -> image11.webp)
                if base not in primary:
                    primary[base] = f  # conservar primera aparición
        files = sorted(primary.values())
        if not files:
            self.stdout.write(self.style.ERROR('No se hallaron imágenes image11..image33 en media/gorras'))
            return

        gorras = list(Gorra.objects.all().order_by('pk'))
        if not gorras:
            self.stdout.write(self.style.WARNING('No hay gorras en la base de datos.'))
            return

        count_imgs = len(files)
        asignadas = 0
        for idx, gorra in enumerate(gorras):
            fname = files[idx % count_imgs]
            # limpiar campos antiguos
            gorra.imagen_blob = None
            gorra.imagen_mime = None
            gorra.imagen_url = ''
            gorra.imagen.name = f'gorras/{fname}'
            gorra.save(update_fields=['imagen', 'imagen_blob', 'imagen_mime', 'imagen_url'])
            asignadas += 1
        self.stdout.write(self.style.SUCCESS(f'Gorras procesadas: {asignadas}. Imágenes utilizadas: {count_imgs} (rotación).'))
