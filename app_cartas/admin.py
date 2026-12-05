from django.contrib import admin
from .models import Carta


# Administrar las cartas
@admin.register(Carta)
class CartaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'subida_por', 'fecha_creacion')
    search_fields = ('titulo', 'descripcion')
