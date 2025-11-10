import os
import shutil
from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from django.contrib.staticfiles import finders

from gorras.models import Gorra

ALLOWED_EXT = ('.svg', '.png', '.jpg', '.jpeg', '.gif', '.webp')


class Command(BaseCommand):
    help = 'Copia imágenes de static/img/ a media/gorras/ y asigna el campo imagen de las gorras correspondientes.'

    def handle(self, *args, **options):
        # localizar carpeta static/img de forma robusta
        src_dir = os.path.join(settings.BASE_DIR, 'static', 'img')
        # revisar STATICFILES_DIRS
        try:
            if not os.path.isdir(src_dir):
                sdirs = getattr(settings, 'STATICFILES_DIRS', []) or []
                for sd in sdirs:
                    candidate = os.path.join(sd, 'img')
                    if os.path.isdir(candidate):
                        src_dir = candidate
                        break
        except Exception:
            pass

        dst_dir = os.path.join(settings.MEDIA_ROOT, 'gorras')
        os.makedirs(dst_dir, exist_ok=True)

        files = []
        try:
            if os.path.isdir(src_dir):
                files = [f for f in os.listdir(src_dir) if f.lower().endswith(ALLOWED_EXT)]
            else:
                # Como fallback, intentar encontrar archivos conocidos mediante finders
                # buscamos patrones comunes img/*.ext dentro de los staticfiles registrados
                # esto es menos eficiente pero robusto para despliegues donde staticfiles
                # están empaquetados en app dirs.
                possible = []
                # No listamos todo el storage; intentamos detectar archivos por nombres comunes
                for name in [f'image11.webp', 'image12.webp', 'gorra1.svg', 'gorra2.svg', 'gorra3.svg']:
                    found = finders.find(f'img/{name}')
                    if found and os.path.isfile(found):
                        possible.append(os.path.basename(found))
                files = possible
        except Exception:
            self.stdout.write(self.style.ERROR(f'No se encontró la carpeta {src_dir} ni archivos estáticos detectables.'))
            return

        copied = 0
        updated = 0
        for fname in files:
            src_path = os.path.join(src_dir, fname) if os.path.isdir(src_dir) else finders.find(f'img/{fname}') or os.path.join(src_dir, fname)
            # ensure unique filename in media/gorras
            dest_name = fname
            dest_path = os.path.join(dst_dir, dest_name)
            counter = 1
            while os.path.exists(dest_path):
                name, ext = os.path.splitext(fname)
                dest_name = f"{name}-{counter}{ext}"
                dest_path = os.path.join(dst_dir, dest_name)
                counter += 1
            try:
                shutil.copy2(src_path, dest_path)
            except Exception as exc:
                self.stdout.write(self.style.WARNING(f'No se pudo copiar {src_path} -> {dest_path}: {exc}'))
                continue
            copied += 1

            # Try to find gorras that reference this static image
            imagen_url = f'img/{fname}'
            qs = Gorra.objects.filter(imagen_url=imagen_url)
            # also try matching by blob (for cases where imagen_url wasn't set)
            if not qs.exists():
                qs = Gorra.objects.filter(Q(imagen_blob__isnull=False) & (Q(imagen__isnull=True) | Q(imagen='')))

            for gorra in qs:
                # set ImageField name relative to MEDIA_ROOT (usar path posix)
                gorra.imagen.name = f'gorras/{dest_name}'
                gorra.save()
                updated += 1

        self.stdout.write(self.style.SUCCESS(f'Archivos copiados: {copied}'))
        self.stdout.write(self.style.SUCCESS(f'Gorras actualizadas con imagen: {updated}'))
