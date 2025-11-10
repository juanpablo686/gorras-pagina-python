import os
import re
from django.core.management.base import BaseCommand
from gorras.models import Gorra

IMAGE_RE = re.compile(r'image(\d+)(-\d+)?\.', re.IGNORECASE)

DESCRIPTORS = [
    'Classic', 'Pro', 'Elite', 'Performance', 'Urban', 'Street', 'Premium', 'Vintage', 'Sport', 'Flex', 'Air', 'Mesh', 'Active'
]

class Command(BaseCommand):
    help = 'Renombra todas las gorras basándose en el número de la imagen (imageNN) con un descriptor rotatorio.'

    def handle(self, *args, **options):
        gorras = Gorra.objects.exclude(imagen__isnull=True).exclude(imagen='').order_by('pk')
        if not gorras:
            self.stdout.write(self.style.WARNING('No hay gorras con imagen para renombrar.'))
            return

        used = set()
        updated = 0
        for g in gorras:
            base = os.path.basename(g.imagen.name)
            m = IMAGE_RE.search(base)
            if not m:
                numero = '00'
            else:
                numero = m.group(1)
            descriptor = DESCRIPTORS[int(numero) % len(DESCRIPTORS)]
            nuevo = f'Cap {numero} {descriptor}'
            # asegurar unicidad
            suffix = 1
            original = nuevo
            while nuevo in used:
                suffix += 1
                nuevo = f'{original}-{suffix}'
            if g.nombre != nuevo:
                g.nombre = nuevo
                g.save(update_fields=['nombre'])
                updated += 1
                used.add(nuevo)
        self.stdout.write(self.style.SUCCESS(f'Gorras renombradas/actualizadas: {updated}'))
