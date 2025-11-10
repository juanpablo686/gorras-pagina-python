import os
import re
from django.core.management.base import BaseCommand
from django.conf import settings
from gorras.models import Gorra

# Aceptar sufijo opcional -N
PATTERN = re.compile(r'^image(\d+)(-\d+)?\.(svg|png|jpe?g|gif|webp|avif)$', re.IGNORECASE)

class Command(BaseCommand):
    help = 'Crea una gorra por cada archivo imageNN.ext en media/gorras que aún no esté referenciado por otra gorra.'

    def handle(self, *args, **options):
        media_dir = os.path.join(settings.MEDIA_ROOT, 'gorras')
        if not os.path.isdir(media_dir):
            self.stdout.write(self.style.ERROR('No existe media/gorras'))
            return
        files = [f for f in os.listdir(media_dir) if PATTERN.match(f)]
        files.sort(key=lambda x: (int(PATTERN.match(x).group(1)), PATTERN.match(x).group(2) or ''))
        if not files:
            self.stdout.write(self.style.WARNING('No se encontraron archivos imageNN.*'))
            return

        # Obtener nombres ya usados en ImageField
        usados = set()
        for g in Gorra.objects.exclude(imagen__isnull=True).exclude(imagen=''):
            # almacenado como gorras/filename
            fname = os.path.basename(g.imagen.name)
            usados.add(fname.lower())

        creadas = 0
        for fname in files:
            if fname.lower() in usados:
                continue
            numero = PATTERN.match(fname).group(1)
            nombre = f'Gorra Auto {numero}'
            descripcion = f'Gorra generada automáticamente desde archivo {fname}.'
            precio = 9.99 + (int(numero) % 20)  # precio base variable
            stock = 5 + (int(numero) % 15)
            g = Gorra(
                nombre=nombre,
                descripcion=descripcion,
                precio=precio,
                stock=stock,
            )
            # establecer imagen name relativo a MEDIA_ROOT
            g.imagen.name = f'gorras/{fname}'
            g.save()
            usados.add(fname.lower())
            creadas += 1
        self.stdout.write(self.style.SUCCESS(f'Gorras creadas nuevas: {creadas}'))
