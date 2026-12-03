from django.db import models
from django.conf import settings


class FranjaAgenda(models.Model):

    # Guardamos los horarios disponibles
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    activa = models.BooleanField(default=True)

    # Mostramos la fecha y la hora de inicio
    def __str__(self):
        return f'{self.fecha} - {self.hora_inicio}'


class Reserva(models.Model):

    # Opciones disponibles para el estado de la reserva
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
    ]

    # Relacionamos la reserva con el usuario que la realiza
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    # Relacionamos la reserva con el horario seleccionado
    franja = models.ForeignKey(
        FranjaAgenda,
        on_delete=models.PROTECT
    )

    # Guardamos el estado y la fecha de la reserva
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='pendiente'
    )

    fecha_reserva = models.DateTimeField(auto_now_add=True)

    # Mostramos el usuario y el horario reservado
    def __str__(self):
        return f'{self.usuario} - {self.franja}'