from datetime import date, time, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from app_agenda.models import FranjaAgenda
from .models import Dedicatoria


Usuario = get_user_model()


class PruebasRangoDedicatorias(TestCase):

    # Preparar dedicatorias en tres fechas distintas
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username='usuario_rango',
            password='12345678'
        )
        self.otro = Usuario.objects.create_user(
            username='otro_rango',
            password='12345678'
        )

        hoy = date.today()
        self.fechas = [hoy + timedelta(days=d) for d in (1, 5, 10)]

        for indice, fecha in enumerate(self.fechas):
            franja = FranjaAgenda.objects.create(
                fecha=fecha,
                hora_inicio=time(8, 0),
                hora_fin=time(9, 0),
                estado='llena'
            )
            Dedicatoria.objects.create(
                usuario=self.usuario,
                contenido=f'contenido_{indice}',
                franja=franja,
                estado='programada'
            )

        # Crear una dedicatoria de otro usuario dentro del rango
        franja_otro = FranjaAgenda.objects.create(
            fecha=self.fechas[1],
            hora_inicio=time(10, 0),
            hora_fin=time(11, 0),
            estado='llena'
        )
        Dedicatoria.objects.create(
            usuario=self.otro,
            contenido='contenido_ajeno',
            franja=franja_otro,
            estado='programada'
        )

        self.client.force_login(self.usuario)
        self.url = reverse('dedicatorias:listado')

    # Comprobar que sin filtro se muestren todas las del usuario
    def test_sin_filtro_muestra_todas(self):
        respuesta = self.client.get(self.url)

        self.assertEqual(len(respuesta.context['dedicatorias']), 3)

    # Comprobar el filtro con fecha inicial y final
    def test_filtrar_por_rango(self):
        respuesta = self.client.get(self.url, {
            'desde': self.fechas[0].isoformat(),
            'hasta': self.fechas[1].isoformat()
        })

        contenidos = {d.contenido for d in respuesta.context['dedicatorias']}
        self.assertEqual(contenidos, {'contenido_0', 'contenido_1'})

    # Comprobar el filtro solo con fecha inicial
    def test_filtrar_solo_desde(self):
        respuesta = self.client.get(self.url, {
            'desde': self.fechas[2].isoformat()
        })

        contenidos = {d.contenido for d in respuesta.context['dedicatorias']}
        self.assertEqual(contenidos, {'contenido_2'})

    # Comprobar que nunca se muestren dedicatorias de otro usuario
    def test_no_muestra_dedicatorias_ajenas(self):
        respuesta = self.client.get(self.url, {
            'desde': self.fechas[1].isoformat(),
            'hasta': self.fechas[1].isoformat()
        })

        contenidos = {d.contenido for d in respuesta.context['dedicatorias']}
        self.assertEqual(contenidos, {'contenido_1'})

    # Comprobar que una fecha inválida no rompa la página
    def test_fecha_invalida(self):
        respuesta = self.client.get(self.url, {'desde': 'no-es-fecha'})

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.context['dedicatorias']), 3)
        self.assertContains(respuesta, 'no son válidas')

    # Comprobar que un rango al revés no filtre
    def test_rango_invertido(self):
        respuesta = self.client.get(self.url, {
            'desde': self.fechas[2].isoformat(),
            'hasta': self.fechas[0].isoformat()
        })

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.context['dedicatorias']), 3)
        self.assertContains(respuesta, 'no puede ser mayor')

    # Comprobar el mensaje cuando el rango no tiene resultados
    def test_rango_sin_resultados(self):
        lejana = date.today() + timedelta(days=100)
        respuesta = self.client.get(self.url, {'desde': lejana.isoformat()})

        self.assertContains(respuesta, 'No hay dedicatorias en ese rango')

    # Comprobar que el filtro exija iniciar sesión
    def test_filtro_exige_sesion(self):
        self.client.logout()
        respuesta = self.client.get(self.url, {'desde': '2030-01-01'})

        self.assertEqual(respuesta.status_code, 302)
