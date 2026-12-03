from django.db import models
from django.conf import settings


class Dedicatoria(models.Model):

    # Definir los estados disponibles de la dedicatoria
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('programada', 'Programada'),
        ('entregada', 'Entregada'),
        ('cancelada', 'Cancelada'),
    ]

    # Relacionar la dedicatoria con el usuario
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    # Guardar el contenido de la dedicatoria
    contenido = models.TextField()

    # Guardar la fecha de creación
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # Relacionar la dedicatoria con el horario
    franja = models.ForeignKey(
        'app_agenda.FranjaAgenda',
        on_delete=models.PROTECT,
    )

    # Guardar el estado de la dedicatoria
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='pendiente'
    )

    # Retornar el usuario de la dedicatoria
    def __str__(self):
        return f'Dedicatoria de {self.usuario}'