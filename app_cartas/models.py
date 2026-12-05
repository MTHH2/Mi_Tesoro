from django.db import models
from django.conf import settings


class Carta(models.Model):

    # Guardar el título y la descripción de la carta
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)

    # Guardar la imagen de la carta
    imagen = models.ImageField(upload_to='cartas/')

    # Relacionar la carta con el usuario que la subió
    subida_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Guardar la fecha de creación
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_creacion']

    # Retornar el título de la carta
    def __str__(self):
        return self.titulo
