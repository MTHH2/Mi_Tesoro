
from datetime import date, time, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from .models import FranjaAgenda, Reserva


Usuario = get_user_model()


class PruebasAgenda(TestCase):

    # Preparar los datos para las pruebas
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username='usuario_prueba',
            password='12345678'
        )

        self.franja = FranjaAgenda.objects.create(
            fecha=date.today() + timedelta(days=1),
            hora_inicio=time(8, 0),
            hora_fin=time(9, 0),
            cupo=1,
            estado='disponible'
        )

    # Comprobar el registro de una franja
    def test_crear_franja_agenda(self):
        self.assertEqual(
            self.franja.estado,
            'disponible'
        )

        self.assertEqual(
            self.franja.cupo,
            1
        )

    # Comprobar el registro de una reserva
    def test_crear_reserva(self):
        reserva = Reserva.objects.create(
            usuario=self.usuario,
            franja=self.franja
        )

        self.assertEqual(reserva.usuario, self.usuario)
        self.assertEqual(reserva.franja, self.franja)
        self.assertEqual(reserva.estado, 'pendiente')

    # Comprobar que no existan dos reservas activas en una franja
    def test_impedir_reservas_duplicadas(self):
        Reserva.objects.create(
            usuario=self.usuario,
            franja=self.franja
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Reserva.objects.create(
                    usuario=self.usuario,
                    franja=self.franja
                )

    # Comprobar que se pueda reservar nuevamente después de cancelar
    def test_reservar_despues_de_cancelar(self):
        reserva = Reserva.objects.create(
            usuario=self.usuario,
            franja=self.franja
        )

        reserva.estado = 'cancelada'
        reserva.save()

        nueva_reserva = Reserva.objects.create(
            usuario=self.usuario,
            franja=self.franja
        )

        self.assertEqual(nueva_reserva.estado, 'pendiente')

    # Comprobar que se conserve el historial de reservas
    def test_conservar_historial_de_reservas(self):
        reserva = Reserva.objects.create(
            usuario=self.usuario,
            franja=self.franja
        )

        reserva.estado = 'cancelada'
        reserva.save()

        self.assertEqual(
            Reserva.objects.filter(franja=self.franja).count(),
            1
        )

        self.assertEqual(
            Reserva.objects.get(id=reserva.id).estado,
            'cancelada'
        )
