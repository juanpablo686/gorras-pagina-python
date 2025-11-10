from django.core.management.base import BaseCommand
from gorras.models import Gorra
import random


class Command(BaseCommand):
    help = 'Renombra gorras que contienen "Gorra demo" usando nombres de marcas y modelos (evita duplicados).'

    def handle(self, *args, **options):
        brands = [
            'Nike', 'Adidas', 'New Era', 'Puma', 'Vans', 'Supreme', 'Reebok', 'Under Armour',
            'Mitchell & Ness', 'Brixton', 'Patagonia', 'The North Face', 'Carhartt', 'Stussy',
            'HUF', 'Obey', 'DC', 'Quiksilver', 'Billabong', 'Hurley'
        ]
        models = ['Classic', 'Snapback', 'Trucker', '5-Panel', 'Dad Cap', 'Bucket', 'Performance']

        qset = Gorra.objects.filter(nombre__icontains='Gorra demo')
        total = qset.count()
        if total == 0:
            self.stdout.write('No se encontraron gorras con "Gorra demo" en el nombre.')
            return

        used = set(Gorra.objects.values_list('nombre', flat=True))
        changed = 0
        idx = 1
        for g in qset:
            # generate a unique name
            attempts = 0
            while True:
                brand = random.choice(brands)
                model = random.choice(models)
                candidate = f'{brand} {model} {idx}'
                idx += 1
                attempts += 1
                if candidate not in used:
                    break
                if attempts > 1000:
                    candidate = f'{brand} {model} {g.pk}'
                    break

            old = g.nombre
            g.nombre = candidate
            g.save()
            used.add(candidate)
            changed += 1
            self.stdout.write(self.style.SUCCESS(f'"{old}" -> "{candidate}"'))

        self.stdout.write(self.style.SUCCESS(f'Gorras renombradas: {changed}'))
