
from datetime import date, time, timedelta

import pytest
from django.contrib.auth import get_user_model

from app_agenda.models import FranjaAgenda
from app_poemas.models import Categoria


Usuario = get_user_model()


# Preparar un usuario para las pruebas
@pytest.fixture
def usuario(db):
    return Usuario.objects.create_user(
        username='usuario_prueba',
        password='12345678'
    )


# Preparar otro usuario para comprobar los permisos
@pytest.fixture
def otro_usuario(db):
    return Usuario.objects.create_user(
        username='otro_usuario',
        password='12345678'
    )


# Preparar una franja horaria disponible
@pytest.fixture
def franja_disponible(db):
    return FranjaAgenda.objects.create(
        fecha=date.today() + timedelta(days=1),
        hora_inicio=time(8, 0),
        hora_fin=time(9, 0),
        cupo=1,
        estado='disponible'
    )


# Preparar una categoría para los poemas
@pytest.fixture
def categoria_poema(db):
    return Categoria.objects.create(
        nombre='Amor',
        descripcion='Poemas relacionados con el amor'
    )
