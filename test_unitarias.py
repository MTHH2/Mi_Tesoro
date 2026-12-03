
from datetime import date, time

import pytest
from django.contrib.auth import get_user_model

from app_agenda.models import FranjaAgenda, Reserva
from app_dedicatorias.models import Dedicatoria
from app_poemas.models import Categoria, Poema, Favorito


Usuario = get_user_model()


# Comprobar el nombre de diferentes categorías
@pytest.mark.parametrize(
    'nombre',
    ['Amor', 'Amistad', 'Reflexión']
)
def test_nombre_categoria(nombre):
    categoria = Categoria(
        nombre=nombre,
        descripcion='Descripción de prueba'
    )

    assert str(categoria) == nombre


# Comprobar el título de diferentes poemas
@pytest.mark.parametrize(
    'titulo',
    ['Un nuevo comienzo', 'Para ti', 'Siempre juntos']
)
def test_titulo_poema(titulo):
    categoria = Categoria(nombre='Amor')

    poema = Poema(
        titulo=titulo,
        contenido='Contenido de prueba',
        categoria=categoria
    )

    assert str(poema) == titulo


# Comprobar la representación de diferentes franjas
@pytest.mark.parametrize(
    'hora_inicio',
    [time(8, 0), time(10, 30), time(14, 0)]
)
def test_representacion_franja(hora_inicio):
    franja = FranjaAgenda(
        fecha=date(2026, 12, 10),
        hora_inicio=hora_inicio
    )

    resultado = str(franja)

    assert '2026-12-10' in resultado
    assert str(hora_inicio) in resultado


# Comprobar la representación de una reserva
def test_representacion_reserva():
    usuario = Usuario(username='cliente')
    franja = FranjaAgenda(
        fecha=date(2026, 12, 10),
        hora_inicio=time(8, 0)
    )

    reserva = Reserva(
        usuario=usuario,
        franja=franja
    )

    assert str(reserva) == f'{usuario} - {franja}'


# Comprobar la representación de una dedicatoria
def test_representacion_dedicatoria():
    usuario = Usuario(username='cliente')

    dedicatoria = Dedicatoria(
        usuario=usuario,
        contenido='Mensaje de prueba'
    )

    assert str(dedicatoria) == 'Dedicatoria de cliente'


# Comprobar la representación de un favorito
def test_representacion_favorito():
    usuario = Usuario(username='cliente')
    categoria = Categoria(nombre='Amor')

    poema = Poema(
        titulo='Para ti',
        contenido='Contenido de prueba',
        categoria=categoria
    )

    favorito = Favorito(
        usuario=usuario,
        poema=poema
    )

    assert str(favorito) == 'cliente - Para ti'


# Comprobar el estado inicial de un poema
def test_estado_inicial_poema():
    poema = Poema(
        titulo='Poema de prueba',
        contenido='Contenido',
        categoria=Categoria(nombre='Amor')
    )

    assert poema.estado == 'borrador'


# Comprobar los valores iniciales de una franja
def test_valores_iniciales_franja():
    franja = FranjaAgenda(
        fecha=date(2026, 12, 10),
        hora_inicio=time(8, 0),
        hora_fin=time(9, 0)
    )

    assert franja.cupo == 1
    assert franja.estado == 'disponible'
