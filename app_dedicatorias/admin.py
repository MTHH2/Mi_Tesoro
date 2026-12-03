from django.contrib import admin
from .models import Dedicatoria


# Administrar las dedicatorias
@admin.register(Dedicatoria)
class DedicatoriaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'franja', 'estado', 'fecha_creacion')
    list_filter = ('estado',)
    search_fields = ('usuario__username', 'contenido')