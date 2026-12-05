import os

from django import forms
from django.core.files.uploadedfile import UploadedFile

from .models import Carta


# Definir los límites de las imágenes permitidas
EXTENSIONES_PERMITIDAS = ('jpg', 'jpeg', 'png', 'webp')
FORMATOS_PERMITIDOS = ('JPEG', 'PNG', 'WEBP')
TAMANO_MAXIMO = 5 * 1024 * 1024
PIXELES_MAXIMOS = 40000000


class CartaForm(forms.ModelForm):

    class Meta:
        model = Carta
        fields = ['titulo', 'descripcion', 'imagen']

    # Validar la imagen subida
    def clean_imagen(self):
        imagen = self.cleaned_data.get('imagen')

        # Revisar solo cuando se sube un archivo nuevo
        if not isinstance(imagen, UploadedFile):
            return imagen

        # Validar el tamaño
        if imagen.size > TAMANO_MAXIMO:
            raise forms.ValidationError(
                'La imagen no puede superar los 5 MB.'
            )

        # Validar la extensión
        extension = os.path.splitext(imagen.name)[1].lower().lstrip('.')
        if extension not in EXTENSIONES_PERMITIDAS:
            raise forms.ValidationError(
                'Formato no permitido. Usa JPG, PNG o WEBP.'
            )

        # Validar el formato real del archivo con Pillow
        if imagen.image.format not in FORMATOS_PERMITIDOS:
            raise forms.ValidationError(
                'El contenido del archivo no es una imagen permitida.'
            )

        # Validar que las dimensiones no sean excesivas
        ancho, alto = imagen.image.size
        if ancho * alto > PIXELES_MAXIMOS:
            raise forms.ValidationError(
                'La imagen tiene dimensiones demasiado grandes.'
            )

        # Volver al inicio del archivo para poder guardarlo
        imagen.seek(0)
        return imagen
