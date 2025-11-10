import os
import re
from django.core.management.base import BaseCommand
from django.conf import settings
from gorras.models import Gorra

# Patrón que acepta imageNN y sufijos -N
PATTERN = re.compile(r'^image(\d+)(-\d+)?\.(svg|png|jpe?g|gif|webp|avif)$', re.IGNORECASE)

class Command(BaseCommand):
    help = 'Asigna imágenes únicas (sin repetición) a todas las gorras usando todos los archivos image*.ext de media/gorras.'

    def handle(self, *args, **options):
        media_dir = os.path.join(settings.MEDIA_ROOT, 'gorras')
        if not os.path.isdir(media_dir):
            self.stdout.write(self.style.ERROR('No existe media/gorras'))
            return

        files = [f for f in os.listdir(media_dir) if PATTERN.match(f)]
        # ordenar por número y luego por sufijo -N
        files.sort(key=lambda x: (int(PATTERN.match(x).group(1)), PATTERN.match(x).group(2) or ''))
        if not files:
            self.stdout.write(self.style.WARNING('No se encontraron archivos image*.ext'))
            return

        gorras = list(Gorra.objects.all().order_by('pk'))
        if not gorras:
            self.stdout.write(self.style.WARNING('No hay gorras en la base de datos'))
            return

        # Crear gorras adicionales si hay más imágenes que registros
        if len(gorras) < len(files):
            faltan = len(files) - len(gorras)
            for fname in files[len(gorras): len(gorras) + faltan]:
                num = PATTERN.match(fname).group(1)
                g = Gorra(
                    nombre=f'Gorra Auto {num}',
                    descripcion=f'Gorra generada automáticamente (completando para {fname}).',
                    precio=9.99 + (int(num) % 20),
                    stock=10
                )
                g.save()
                gorras.append(g)

        # Reasignar para que cada archivo se use exactamente una vez
        asignadas = 0
        for gorra, fname in zip(gorras, files):
            # limpiar campos secundarios y sobreescribir siempre para garantizar unicidad
            gorra.imagen_blob = None
            gorra.imagen_mime = None
            gorra.imagen_url = ''
            gorra.imagen.name = f'gorras/{fname}'
            gorra.save(update_fields=['imagen', 'imagen_blob', 'imagen_mime', 'imagen_url'])
            asignadas += 1

        self.stdout.write(self.style.SUCCESS(f'Imágenes únicas asignadas: {asignadas} / {len(files)}'))
