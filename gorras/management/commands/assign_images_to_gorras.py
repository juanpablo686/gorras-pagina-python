import os
import re
from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from gorras.models import Gorra


class Command(BaseCommand):
    help = 'Asigna secuencialmente imágenes de media/gorras/ a gorras. Use --force para reasignar aunque ya tengan imagen.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Reasignar imágenes a todas las gorras aunque ya tengan imagen')

    def handle(self, *args, **options):
        force = options.get('force', False)
        media_dir = os.path.join(settings.MEDIA_ROOT, 'gorras')
        if not os.path.isdir(media_dir):
            self.stdout.write(self.style.ERROR(f'No existe {media_dir}. Ejecuta sync_images_to_media primero.'))
            return

        # aceptar imágenes que sigan patrón imageN.ext
        pattern = re.compile(r'^image\d+\.(svg|png|jpe?g|gif|webp|avif)$', re.IGNORECASE)
        files = [f for f in os.listdir(media_dir) if os.path.isfile(os.path.join(media_dir, f)) and pattern.match(f)]
        if not files:
            self.stdout.write(self.style.ERROR('No se encontraron archivos imageN.* en media/gorras/.'))
            return

        files.sort()
        if force:
            gorras_qs = Gorra.objects.all()
        else:
            gorras_qs = Gorra.objects.filter(Q(imagen__isnull=True) | Q(imagen=''))
        gorras = list(gorras_qs)
        if not gorras:
            self.stdout.write(self.style.SUCCESS('Todas las gorras ya tienen imagen asignada.'))
            return

        assigned = 0
        file_count = len(files)
        idx = 0
        for gorra in gorras:
            fname = files[idx % file_count]
            # asignar ruta posix relativa a MEDIA_ROOT
            gorra.imagen.name = f'gorras/{fname}'
            gorra.save()
            assigned += 1
            idx += 1

        self.stdout.write(self.style.SUCCESS(f'Imágenes asignadas: {assigned} (usando {file_count} archivos de media/gorras)'))
