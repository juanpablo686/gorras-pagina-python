from django.contrib import admin
from .models import Gorra


@admin.register(Gorra)
class GorraAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'stock', 'creada')
    search_fields = ('nombre',)
