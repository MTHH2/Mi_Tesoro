from django.db import models
from django.conf import settings


class Categoria(models.Model):

    # Guardar el nombre y la descripción de la categoría
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()

    # Retornar el nombre de la categoría
    def __str__(self):
        return self.nombre


class Poema(models.Model):

    # Definir los estados disponibles del poema
    ESTADOS = [
        ('borrador', 'Borrador'),
        ('publicado', 'Publicado'),
        ('archivado', 'Archivado'),
    ]

    # Guardar la información del poema
    titulo = models.CharField(max_length=150)
    contenido = models.TextField()

    # Relacionar el poema con su categoría
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT
    )

    # Guardar el estado y la fecha de creación
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='borrador'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # Retornar el título del poema
    def __str__(self):
        return self.titulo


class Favorito(models.Model):

    # Relacionar el usuario con el poema seleccionado
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    poema = models.ForeignKey(
        Poema,
        on_delete=models.CASCADE
    )

    # Guardar la fecha en que se agregó el favorito
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # Retornar el usuario y el poema
    def __str__(self):
        return f'{self.usuario} - {self.poema}'