
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError

from .models import Categoria, Poema, Favorito


Usuario = get_user_model()


class PruebasPropiasMiTesoro(TestCase):

    # Preparar los datos para las pruebas
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username='usuario_poemas',
            password='12345678'
        )

        self.categoria = Categoria.objects.create(
            nombre='Amor',
            descripcion='Poemas relacionados con el amor'
        )

        self.poema = Poema.objects.create(
            titulo='Un nuevo comienzo',
            contenido='Cada día representa una nueva oportunidad.',
            categoria=self.categoria
        )

    # Comprobar que el poema conserve su categoría
    def test_poema_asociado_a_su_categoria(self):
        self.assertEqual(
            self.poema.categoria.nombre,
            'Amor'
        )

    # Comprobar que el usuario pueda guardar un poema favorito
    def test_registrar_poema_favorito(self):
        favorito = Favorito.objects.create(
            usuario=self.usuario,
            poema=self.poema
        )

        self.assertEqual(favorito.usuario, self.usuario)
        self.assertEqual(favorito.poema, self.poema)

    # Comprobar que no se elimine una categoría utilizada
    def test_proteger_categoria_con_poemas(self):
        with self.assertRaises(ProtectedError):
            self.categoria.delete()
