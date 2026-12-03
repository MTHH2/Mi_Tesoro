from django.db import models
from django.conf import settings
from django.db.models import Q


class FranjaAgenda(models.Model):

    # Definir los estados disponibles del horario
    ESTADOS = [
        ('disponible', 'Disponible'),
        ('llena', 'Llena'),
        ('inactiva', 'Inactiva'),
    ]

    # Guardar la fecha y el horario
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    # Definir el cupo disponible
    cupo = models.PositiveIntegerField(default=1)

    # Guardar el estado del horario
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='disponible'
    )

    # Retornar la fecha y la hora de inicio
    def __str__(self):
        return f'{self.fecha} - {self.hora_inicio}'


class Reserva(models.Model):

    # Definir los estados disponibles de la reserva
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
    ]

    # Relacionar la reserva con el usuario
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    # Relacionar la reserva con la franja horaria
    franja = models.ForeignKey(
        FranjaAgenda,
        on_delete=models.PROTECT
    )

    # Guardar el estado de la reserva
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='pendiente'
    )

    # Guardar la fecha en que se realizó la reserva
    fecha_reserva = models.DateTimeField(auto_now_add=True)

    class Meta:

        # Permitir una sola reserva activa por franja
        constraints = [
            models.UniqueConstraint(
                fields=['franja'],
                condition=Q(estado__in=['pendiente', 'confirmada']),
                name='una_reserva_activa_por_franja'
            )
        ]

    # Retornar el usuario y la franja reservada
    def __str__(self):
        return f'{self.usuario} - {self.franja}'