
from datetime import date, time, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model

from app_agenda.models import FranjaAgenda
from .models import Dedicatoria


Usuario = get_user_model()


class PruebasDedicatorias(TestCase):

    # Preparar los datos para las pruebas
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username='usuario_dedicatoria',
            password='12345678'
        )

        self.franja = FranjaAgenda.objects.create(
            fecha=date.today() + timedelta(days=1),
            hora_inicio=time(9, 0),
            hora_fin=time(10, 0),
            cupo=1,
            estado='disponible'
        )

    # Comprobar el registro de una dedicatoria
    def test_crear_dedicatoria(self):
        dedicatoria = Dedicatoria.objects.create(
            usuario=self.usuario,
            contenido='Feliz cumpleaños',
            franja=self.franja,
            estado='programada'
        )

        self.assertEqual(dedicatoria.contenido, 'Feliz cumpleaños')

    # Comprobar la relación entre dedicatoria y usuario
    def test_dedicatoria_asociada_al_usuario(self):
        dedicatoria = Dedicatoria.objects.create(
            usuario=self.usuario,
            contenido='Te deseo lo mejor',
            franja=self.franja
        )

        self.assertEqual(dedicatoria.usuario, self.usuario)

    # Comprobar el estado inicial de la dedicatoria
    def test_estado_inicial_dedicatoria(self):
        dedicatoria = Dedicatoria.objects.create(
            usuario=self.usuario,
            contenido='Un mensaje especial',
            franja=self.franja
        )

        self.assertEqual(dedicatoria.estado, 'pendiente')

    # Comprobar que se pueda cancelar sin eliminar el registro
    def test_conservar_dedicatoria_cancelada(self):
        dedicatoria = Dedicatoria.objects.create(
            usuario=self.usuario,
            contenido='Mensaje de prueba',
            franja=self.franja,
            estado='programada'
        )

        dedicatoria.estado = 'cancelada'
        dedicatoria.save()

        dedicatoria_actualizada = Dedicatoria.objects.get(
            id=dedicatoria.id
        )

        self.assertEqual(dedicatoria_actualizada.estado, 'cancelada')
        self.assertEqual(Dedicatoria.objects.count(), 1)
