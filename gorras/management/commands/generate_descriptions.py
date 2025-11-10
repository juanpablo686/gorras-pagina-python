from django.core.management.base import BaseCommand
from gorras.models import Gorra
import re

class Command(BaseCommand):
    help = 'Genera descripciones personalizadas para todas las gorras basadas en su nombre'

    def handle(self, *args, **options):
        # Plantillas de descripción por tipo
        descriptions = {
            'classic': [
                'Gorra clásica de diseño atemporal, perfecta para cualquier ocasión. Confeccionada con materiales de primera calidad.',
                'Diseño tradicional que nunca pasa de moda. Ideal para el uso diario con comodidad garantizada.',
                'Estilo clásico refinado con acabados de alta calidad. Una pieza esencial en tu colección.',
            ],
            'vintage': [
                'Gorra vintage con carácter retro único. Perfecta para los amantes del estilo nostálgico.',
                'Diseño inspirado en las décadas pasadas con un toque moderno. Estilo atemporal garantizado.',
                'Look vintage auténtico que destaca en cualquier outfit. Fabricada con atención al detalle.',
            ],
            'urban': [
                'Gorra urbana con estilo contemporáneo. Perfecta para la ciudad y el streetwear moderno.',
                'Diseño urbano vanguardista que refleja las últimas tendencias. Comodidad y estilo unidos.',
                'Look street style actualizado con materiales resistentes. Ideal para el día a día urbano.',
            ],
            'sport': [
                'Gorra deportiva con tecnología de ventilación. Perfecta para actividades físicas y outdoor.',
                'Diseño deportivo funcional con ajuste cómodo. Ideal para entrenamientos y aventuras.',
                'Estilo atlético con materiales transpirables. Combina rendimiento y diseño moderno.',
            ],
            'premium': [
                'Gorra premium de edición limitada. Confeccionada con los mejores materiales del mercado.',
                'Diseño exclusivo con acabados de lujo. Una inversión en estilo y calidad superior.',
                'Elegancia y distinción en cada detalle. Para quienes buscan lo mejor en accesorios.',
            ],
            'casual': [
                'Gorra casual versátil para el día a día. Combina con cualquier look de forma natural.',
                'Diseño relajado y cómodo perfecto para cualquier ocasión informal. Estilo sin esfuerzo.',
                'Look casual elegante con toque distintivo. Ideal para uso cotidiano con personalidad.',
            ],
            'trendy': [
                'Gorra trendy con las últimas tendencias de moda. Para quienes marcan estilo.',
                'Diseño vanguardista que sigue las últimas modas urbanas. Destaca donde vayas.',
                'Estilo fashion-forward con detalles únicos. Perfecta para los amantes de la moda.',
            ],
            'retro': [
                'Gorra retro con inspiración nostálgica. Revive los mejores estilos del pasado.',
                'Diseño vintage actualizado con toques modernos. Fusión perfecta de épocas.',
                'Look retro-chic que nunca decepciona. Calidad y estilo unidos en una pieza única.',
            ]
        }

        gorras = Gorra.objects.all()
        updated = 0
        
        for gorra in gorras:
            nombre_lower = gorra.nombre.lower()
            
            # Determinar categoría basada en palabras clave del nombre
            if any(word in nombre_lower for word in ['classic', 'traditional', 'timeless']):
                category = 'classic'
            elif any(word in nombre_lower for word in ['vintage', 'retro', 'nostalgic']):
                category = 'vintage'
            elif any(word in nombre_lower for word in ['urban', 'street', 'city']):
                category = 'urban'
            elif any(word in nombre_lower for word in ['sport', 'athletic', 'active']):
                category = 'sport'
            elif any(word in nombre_lower for word in ['premium', 'luxury', 'elite', 'exclusive']):
                category = 'premium'
            elif any(word in nombre_lower for word in ['trendy', 'modern', 'fashion']):
                category = 'trendy'
            elif any(word in nombre_lower for word in ['retro', 'old school', 'throwback']):
                category = 'retro'
            else:
                category = 'casual'
            
            # Seleccionar descripción basada en índice numérico si existe
            match = re.search(r'\d+', gorra.nombre)
            if match:
                num = int(match.group())
                desc_list = descriptions[category]
                desc_index = num % len(desc_list)
                new_description = desc_list[desc_index]
            else:
                # Si no hay número, usar la primera descripción
                new_description = descriptions[category][0]
            
            gorra.descripcion = new_description
            gorra.save()
            updated += 1
            
            self.stdout.write(
                self.style.SUCCESS(f'✓ {gorra.nombre}: {new_description[:60]}...')
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✅ Actualizadas {updated} gorras con descripciones personalizadas')
        )
