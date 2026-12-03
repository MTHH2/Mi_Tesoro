from django.db import models
from django.conf import settings


class Categoria(models.Model):

    # Guardamos la información de cada categoría
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # Mostramos el nombre de la categoría
    def __str__(self):
        return self.nombre


class Poema(models.Model):

    # Guardamos la información de cada poema
    titulo = models.CharField(max_length=150)
    contenido = models.TextField()

    # Relacionamos cada poema con una categoría
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    # Mostramos el título del poema
    def __str__(self):
        return self.titulo


class Favorito(models.Model):

    # Relacionamos un usuario con un poema favorito
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    poema = models.ForeignKey(
        Poema,
        on_delete=models.CASCADE
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # Mostramos el usuario y el poema guardado
    def __str__(self):
        return f'{self.usuario} - {self.poema}'