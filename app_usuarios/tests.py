
from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.urls import reverse


class PruebasUsuarios(TestCase):

    # Preparar los usuarios y grupos para las pruebas
    def setUp(self):
        self.cliente_grupo, creado = Group.objects.get_or_create(
            name='Cliente'
        )

        self.admin_grupo, creado = Group.objects.get_or_create(
            name='Administrador'
        )

        self.cliente = User.objects.create_user(
            username='cliente_prueba',
            password='12345678'
        )
        self.cliente.groups.add(self.cliente_grupo)

        self.administrador = User.objects.create_user(
            username='admin_prueba',
            password='12345678'
        )
        self.administrador.groups.add(self.admin_grupo)

    # Comprobar el registro de un usuario
    def test_registrar_usuario(self):
        respuesta = self.client.post(
            reverse('usuarios:registro'),
            {
                'username': 'nuevo_usuario',
                'email': 'nuevo@gmail.com',
                'password': '12345678'
            }
        )

        self.assertRedirects(
            respuesta,
            reverse('usuarios:login')
        )

        self.assertTrue(
            User.objects.filter(username='nuevo_usuario').exists()
        )

    # Comprobar la asignación automática del grupo Cliente
    def test_asignar_grupo_cliente(self):
        self.client.post(
            reverse('usuarios:registro'),
            {
                'username': 'usuario_nuevo',
                'email': 'usuario@gmail.com',
                'password': '12345678'
            }
        )

        usuario = User.objects.get(username='usuario_nuevo')

        self.assertTrue(
            usuario.groups.filter(name='Cliente').exists()
        )

    # Comprobar que no se permita registrar usuarios duplicados
    def test_impedir_usuario_duplicado(self):
        respuesta = self.client.post(
            reverse('usuarios:registro'),
            {
                'username': 'cliente_prueba',
                'email': 'otro@gmail.com',
                'password': '12345678'
            }
        )

        self.assertRedirects(
            respuesta,
            reverse('usuarios:registro')
        )

        self.assertEqual(
            User.objects.filter(username='cliente_prueba').count(),
            1
        )

    # Comprobar el inicio de sesión
    def test_iniciar_sesion_correctamente(self):
        respuesta = self.client.post(
            reverse('usuarios:login'),
            {
                'username': 'cliente_prueba',
                'password': '12345678'
            }
        )

        self.assertRedirects(
            respuesta,
            reverse('usuarios:inicio'),
            fetch_redirect_response=False
        )

    # Comprobar el rechazo de credenciales incorrectas
    def test_rechazar_credenciales_incorrectas(self):
        respuesta = self.client.post(
            reverse('usuarios:login'),
            {
                'username': 'cliente_prueba',
                'password': 'incorrecta'
            }
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(
            respuesta.wsgi_request.user.is_authenticated
        )

    # Comprobar el acceso del administrador a su panel
    def test_acceso_panel_administrador(self):
        self.client.force_login(self.administrador)

        respuesta = self.client.get(
            reverse('usuarios:panel_administrador')
        )

        self.assertEqual(respuesta.status_code, 200)

    # Comprobar que el cliente no acceda al panel administrador
    def test_impedir_acceso_cliente_a_panel_administrador(self):
        self.client.force_login(self.cliente)

        respuesta = self.client.get(
            reverse('usuarios:panel_administrador')
        )

        self.assertRedirects(
            respuesta,
            reverse('usuarios:inicio'),
            fetch_redirect_response=False
        )

    # Comprobar el acceso del cliente a su panel
    def test_acceso_panel_cliente(self):
        self.client.force_login(self.cliente)

        respuesta = self.client.get(
            reverse('usuarios:panel_cliente')
        )

        self.assertEqual(respuesta.status_code, 200)

    # Comprobar que un usuario sin sesión no acceda a los paneles
    def test_impedir_acceso_sin_sesion(self):
        respuesta = self.client.get(
            reverse('usuarios:panel_cliente')
        )

        self.assertRedirects(
            respuesta,
            reverse('usuarios:login')
        )

    # Comprobar el cierre de sesión
    def test_cerrar_sesion(self):
        self.client.force_login(self.cliente)

        respuesta = self.client.get(
            reverse('usuarios:cerrar_sesion')
        )

        self.assertRedirects(
            respuesta,
            reverse('usuarios:login')
        )

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )
