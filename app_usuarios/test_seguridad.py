from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.urls import reverse


class PruebasSeguridad(TestCase):

    # Preparar los usuarios para las pruebas
    def setUp(self):
        grupo_cliente, creado = Group.objects.get_or_create(name='Cliente')

        self.cliente = User.objects.create_user(
            username='cliente_seguridad',
            password='12345678'
        )
        self.cliente.groups.add(grupo_cliente)

        self.superusuario = User.objects.create_superuser(
            username='super_seguridad',
            password='12345678'
        )

        # Listar las páginas privadas que se van a comprobar
        self.rutas_privadas = [
            reverse('usuarios:panel_cliente'),
            reverse('poemas:listado'),
            reverse('dedicatorias:listado'),
            reverse('agenda:listado'),
            reverse('cartas:listado'),
        ]

    # Comprobar que las páginas privadas no se guarden en la caché
    def test_paginas_privadas_sin_cache(self):
        self.client.force_login(self.cliente)

        for ruta in self.rutas_privadas:
            respuesta = self.client.get(ruta)

            self.assertEqual(respuesta.status_code, 200)
            cache = respuesta['Cache-Control']
            self.assertIn('no-store', cache)
            self.assertIn('no-cache', cache)
            self.assertIn('max-age=0', cache)

    # Comprobar el acceso directo a las páginas privadas tras cerrar sesión
    def test_acceso_directo_despues_de_cerrar_sesion(self):
        self.client.force_login(self.cliente)
        self.client.get(reverse('usuarios:cerrar_sesion'))

        for ruta in self.rutas_privadas:
            respuesta = self.client.get(ruta)

            self.assertEqual(respuesta.status_code, 302)
            self.assertIn(reverse('usuarios:login'), respuesta['Location'])

    # Comprobar que la redirección tras cerrar sesión no muestre contenido privado
    def test_cerrar_sesion_no_muestra_contenido(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get(
            reverse('usuarios:cerrar_sesion'),
            follow=True
        )

        self.assertNotContains(respuesta, 'cliente_seguridad')
        self.assertIn('no-store', respuesta['Cache-Control'])

    # Comprobar que los archivos estáticos conserven su caché
    def test_estaticos_sin_cabecera_de_no_cache(self):
        respuesta = self.client.get('/static/css/estilos.css')

        self.assertNotIn('no-store', respuesta.get('Cache-Control', ''))

    # Comprobar que el superusuario sin grupo llegue al panel administrador
    def test_superusuario_accede_al_panel_administrador(self):
        self.client.force_login(self.superusuario)

        respuesta = self.client.get(reverse('usuarios:inicio'))
        self.assertRedirects(
            respuesta,
            reverse('usuarios:panel_administrador'),
            fetch_redirect_response=False
        )

        respuesta = self.client.get(reverse('usuarios:panel_administrador'))
        self.assertEqual(respuesta.status_code, 200)

    # Comprobar que el superusuario entre al panel de Django
    def test_superusuario_accede_al_admin_de_django(self):
        self.client.force_login(self.superusuario)

        respuesta = self.client.get('/admin/')

        self.assertEqual(respuesta.status_code, 200)

    # Comprobar que el cliente no entre al panel de Django
    def test_cliente_no_accede_al_admin_de_django(self):
        self.client.force_login(self.cliente)

        respuesta = self.client.get('/admin/')

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('/admin/login/', respuesta['Location'])
