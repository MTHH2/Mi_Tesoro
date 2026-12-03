from django.db import models
from django.conf import settings


class Dedicatoria(models.Model):

    # Relacionamos cada dedicatoria con el usuario que la crea
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    # Guardamos la información de la dedicatoria
    titulo = models.CharField(max_length=150)
    contenido = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    # Mostramos el título de la dedicatoria
    def __str__(self):
        return self.titulo