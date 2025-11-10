
from django.db import models
from django.core.validators import MinValueValidator
from django.db.models import ImageField


class Gorra(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0.01)])
    stock = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    # imagen subida por el usuario (opcional)
    imagen = ImageField(upload_to='gorras/', blank=True, null=True)
    # imagen_url permite usar imágenes estáticas dentro de static/ (por ejemplo 'img/gorra1.svg')
    imagen_url = models.CharField(max_length=255, blank=True, null=True)
    # imagen_blob almacena la imagen en base64 en la base de datos (opcional)
    imagen_blob = models.TextField(blank=True, null=True)
    imagen_mime = models.CharField(max_length=50, blank=True, null=True)
    creada = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        # show price with two decimals
        return f"{self.nombre} - ${self.precio:.2f}"
