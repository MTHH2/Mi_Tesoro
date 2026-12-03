from django.contrib import admin
from .models import FranjaAgenda, Reserva


# Administrar las franjas horarias
@admin.register(FranjaAgenda)
class FranjaAgendaAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'hora_inicio', 'hora_fin', 'cupo', 'estado')
    list_filter = ('fecha', 'estado')
    search_fields = ('fecha',)


# Administrar las reservas
@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'franja', 'estado', 'fecha_reserva')
    list_filter = ('estado',)
    search_fields = ('usuario__username',)