import io
import shutil
import tempfile

from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import User, Group, Permission
from django.urls import reverse
from PIL import Image

from .models import Carta


# Usar una carpeta temporal para no tocar los archivos reales
CARPETA_MEDIA = tempfile.mkdtemp()


# Crear una imagen válida en memoria
def crear_imagen(nombre='carta.png', formato='PNG', tamano=(20, 20)):
    contenido = io.BytesIO()
    Image.new('RGB', tamano, 'navy').save(contenido, formato)
    return SimpleUploadedFile(
        nombre,
        contenido.getvalue(),
        content_type='image/png'
    )


@override_settings(MEDIA_ROOT=CARPETA_MEDIA)
class PruebasCartas(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(CARPETA_MEDIA, ignore_errors=True)

    # Preparar los usuarios para las pruebas
    def setUp(self):
        grupo_cliente, creado = Group.objects.get_or_create(name='Cliente')

        self.cliente = User.objects.create_user(
            username='cliente_carta',
            password='12345678'
        )
        self.cliente.groups.add(grupo_cliente)

        self.superusuario = User.objects.create_superuser(
            username='super_carta',
            password='12345678'
        )

    # Subir una carta como superusuario
    def subir_carta(self, archivo, titulo='Primera carta'):
        return self.client.post(
            reverse('cartas:subir'),
            {'titulo': titulo, 'descripcion': '', 'imagen': archivo}
        )

    # Comprobar que el superusuario pueda subir una carta
    def test_superusuario_sube_carta(self):
        self.client.force_login(self.superusuario)

        respuesta = self.subir_carta(crear_imagen())

        self.assertRedirects(respuesta, reverse('cartas:listado'))
        carta = Carta.objects.get()
        self.assertEqual(carta.subida_por, self.superusuario)

    # Comprobar que el cliente no pueda subir cartas
    def test_cliente_no_sube_carta(self):
        self.client.force_login(self.cliente)

        respuesta = self.subir_carta(crear_imagen())

        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(Carta.objects.count(), 0)

    # Comprobar que el cliente no vea el formulario de subida
    def test_cliente_no_accede_al_formulario(self):
        self.client.force_login(self.cliente)

        respuesta = self.client.get(reverse('cartas:subir'))

        self.assertEqual(respuesta.status_code, 403)
        self.assertTemplateUsed(respuesta, '403.html')

    # Comprobar que un usuario sin sesión vaya al inicio de sesión
    def test_sin_sesion_redirige_al_login(self):
        for ruta in [reverse('cartas:subir'), reverse('cartas:listado')]:
            respuesta = self.client.get(ruta)

            self.assertEqual(respuesta.status_code, 302)
            self.assertIn(reverse('usuarios:login'), respuesta['Location'])

    # Comprobar que se rechace un archivo que no es imagen
    def test_rechazar_archivo_que_no_es_imagen(self):
        self.client.force_login(self.superusuario)

        falso = SimpleUploadedFile(
            'falsa.png',
            b'esto no es una imagen',
            content_type='image/png'
        )
        respuesta = self.subir_carta(falso)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Carta.objects.count(), 0)

    # Comprobar que se rechace una extensión no permitida
    def test_rechazar_extension_no_permitida(self):
        self.client.force_login(self.superusuario)

        archivo = crear_imagen(nombre='carta.gif', formato='GIF')
        respuesta = self.subir_carta(archivo)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Carta.objects.count(), 0)

    # Comprobar que se rechace una imagen con extensión cambiada
    def test_rechazar_formato_real_no_permitido(self):
        self.client.force_login(self.superusuario)

        archivo = crear_imagen(nombre='carta.png', formato='GIF')
        respuesta = self.subir_carta(archivo)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Carta.objects.count(), 0)

    # Comprobar el límite de tamaño
    def test_rechazar_imagen_demasiado_grande(self):
        self.client.force_login(self.superusuario)

        # Crear una imagen válida con relleno hasta superar los 5 MB
        contenido = io.BytesIO()
        Image.new('RGB', (20, 20), 'navy').save(contenido, 'PNG')
        grande = SimpleUploadedFile(
            'grande.png',
            contenido.getvalue() + b'0' * (6 * 1024 * 1024),
            content_type='image/png'
        )
        respuesta = self.subir_carta(grande)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Carta.objects.count(), 0)

    # Comprobar que el cliente vea la imagen con sesión iniciada
    def test_cliente_ve_imagen_con_sesion(self):
        self.client.force_login(self.superusuario)
        self.subir_carta(crear_imagen())
        carta = Carta.objects.get()

        self.client.force_login(self.cliente)
        respuesta = self.client.get(reverse('cartas:imagen', args=[carta.id]))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta['Content-Type'], 'image/png')
        respuesta.close()

        # Comprobar que sin sesión no se vea la imagen
        self.client.logout()
        respuesta = self.client.get(reverse('cartas:imagen', args=[carta.id]))
        self.assertEqual(respuesta.status_code, 302)

    # Comprobar que el cliente no edite ni elimine cartas
    def test_cliente_no_edita_ni_elimina(self):
        carta = Carta.objects.create(
            titulo='Carta existente',
            imagen=crear_imagen()
        )

        self.client.force_login(self.cliente)

        respuesta = self.client.post(
            reverse('cartas:editar', args=[carta.id]),
            {'titulo': 'Cambiado'}
        )
        self.assertEqual(respuesta.status_code, 403)

        respuesta = self.client.post(
            reverse('cartas:eliminar', args=[carta.id])
        )
        self.assertEqual(respuesta.status_code, 403)

        carta.refresh_from_db()
        self.assertEqual(carta.titulo, 'Carta existente')

    # Comprobar que el superusuario reemplace y elimine cartas
    def test_superusuario_edita_y_elimina(self):
        self.client.force_login(self.superusuario)
        self.subir_carta(crear_imagen())
        carta = Carta.objects.get()
        nombre_anterior = carta.imagen.name

        respuesta = self.client.post(
            reverse('cartas:editar', args=[carta.id]),
            {
                'titulo': 'Carta nueva',
                'descripcion': '',
                'imagen': crear_imagen(nombre='otra.png')
            }
        )
        self.assertRedirects(respuesta, reverse('cartas:listado'))

        carta.refresh_from_db()
        self.assertEqual(carta.titulo, 'Carta nueva')
        self.assertNotEqual(carta.imagen.name, nombre_anterior)
        self.assertFalse(carta.imagen.storage.exists(nombre_anterior))

        self.client.post(reverse('cartas:eliminar', args=[carta.id]))
        self.assertEqual(Carta.objects.count(), 0)

    # Comprobar que un permiso asignado manualmente permita subir
    def test_usuario_con_permiso_sube_carta(self):
        permiso = Permission.objects.get(codename='add_carta')
        self.cliente.user_permissions.add(permiso)

        self.client.force_login(self.cliente)
        respuesta = self.subir_carta(crear_imagen())

        self.assertRedirects(respuesta, reverse('cartas:listado'))

    # Comprobar que el botón de subir solo aparezca con permiso
    def test_boton_subir_solo_con_permiso(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get(reverse('cartas:listado'))
        self.assertNotContains(respuesta, reverse('cartas:subir'))

        self.client.force_login(self.superusuario)
        respuesta = self.client.get(reverse('cartas:listado'))
        self.assertContains(respuesta, reverse('cartas:subir'))
