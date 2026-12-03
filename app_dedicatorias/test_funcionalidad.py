
from datetime import date, time, timedelta

import pytest
from django.urls import reverse

from app_agenda.models import FranjaAgenda, Reserva
from app_dedicatorias.models import Dedicatoria
from app_poemas.models import Poema


pytestmark = pytest.mark.django_db


# Comprobar que no se registre una dedicatoria sin contenido
def test_rechazar_dedicatoria_sin_contenido(
    client, usuario, franja_disponible
):
    client.force_login(usuario)

    respuesta = client.post(
        reverse('dedicatorias:registrar'),
        {
            'contenido': '',
            'franja': franja_disponible.id
        }
    )

    assert respuesta.status_code == 302
    assert Dedicatoria.objects.count() == 0


# Comprobar que no se registre una dedicatoria sin franja
def test_rechazar_dedicatoria_sin_franja(
    client, usuario
):
    client.force_login(usuario)

    respuesta = client.post(
        reverse('dedicatorias:registrar'),
        {
            'contenido': 'Un mensaje especial',
            'franja': ''
        }
    )

    assert respuesta.status_code == 302
    assert Dedicatoria.objects.count() == 0


# Comprobar que no se permita reservar una fecha pasada
def test_rechazar_franja_con_fecha_pasada(
    client, usuario
):
    client.force_login(usuario)

    franja = FranjaAgenda.objects.create(
        fecha=date.today() - timedelta(days=1),
        hora_inicio=time(8, 0),
        hora_fin=time(9, 0),
        cupo=1,
        estado='disponible'
    )

    respuesta = client.post(
        reverse('dedicatorias:registrar'),
        {
            'contenido': 'Mensaje de prueba',
            'franja': franja.id
        }
    )

    assert respuesta.status_code == 302
    assert Dedicatoria.objects.count() == 0


# Comprobar que no se pueda reservar una franja ocupada
def test_rechazar_franja_no_disponible(
    client, usuario
):
    client.force_login(usuario)

    franja = FranjaAgenda.objects.create(
        fecha=date.today() + timedelta(days=1),
        hora_inicio=time(8, 0),
        hora_fin=time(9, 0),
        cupo=1,
        estado='llena'
    )

    respuesta = client.post(
        reverse('dedicatorias:registrar'),
        {
            'contenido': 'Mensaje de prueba',
            'franja': franja.id
        }
    )

    assert respuesta.status_code == 404
    assert Dedicatoria.objects.count() == 0


# Comprobar el registro completo de una dedicatoria y su reserva
def test_registrar_dedicatoria_y_ocupar_franja(
    client, usuario, franja_disponible
):
    client.force_login(usuario)

    respuesta = client.post(
        reverse('dedicatorias:registrar'),
        {
            'contenido': 'Un mensaje especial',
            'franja': franja_disponible.id
        }
    )

    franja_disponible.refresh_from_db()

    assert respuesta.status_code == 302
    assert Dedicatoria.objects.count() == 1
    assert Reserva.objects.count() == 1
    assert franja_disponible.estado == 'llena'


# Comprobar la cancelación de una dedicatoria y su reserva
def test_cancelar_dedicatoria_y_liberar_franja(
    client, usuario, franja_disponible
):
    client.force_login(usuario)

    reserva = Reserva.objects.create(
        usuario=usuario,
        franja=franja_disponible
    )

    dedicatoria = Dedicatoria.objects.create(
        usuario=usuario,
        contenido='Mensaje de prueba',
        franja=franja_disponible,
        estado='programada'
    )

    franja_disponible.estado = 'llena'
    franja_disponible.save()

    respuesta = client.post(
        reverse(
            'dedicatorias:cancelar',
            args=[dedicatoria.id]
        )
    )

    dedicatoria.refresh_from_db()
    reserva.refresh_from_db()
    franja_disponible.refresh_from_db()

    assert respuesta.status_code == 302
    assert dedicatoria.estado == 'cancelada'
    assert reserva.estado == 'cancelada'
    assert franja_disponible.estado == 'disponible'


# Comprobar que una franja no permita dos reservas activas
def test_impedir_dos_reservas_en_la_misma_franja(
    client, usuario, franja_disponible
):
    client.force_login(usuario)

    Reserva.objects.create(
        usuario=usuario,
        franja=franja_disponible
    )

    respuesta = client.post(
        reverse('dedicatorias:registrar'),
        {
            'contenido': 'Otra dedicatoría',
            'franja': franja_disponible.id
        }
    )

    assert respuesta.status_code == 302
    assert Reserva.objects.count() == 1
    assert Dedicatoria.objects.count() == 0


# Comprobar que el listado de poemas muestre solamente publicados
def test_listar_solo_poemas_publicados(
    client, usuario, categoria_poema
):
    client.force_login(usuario)

    poema_publicado = Poema.objects.create(
        titulo='Poema publicado',
        contenido='Contenido publicado',
        categoria=categoria_poema,
        estado='publicado'
    )

    Poema.objects.create(
        titulo='Poema borrador',
        contenido='Contenido privado',
        categoria=categoria_poema,
        estado='borrador'
    )

    respuesta = client.get(reverse('poemas:listado'))

    poemas = list(respuesta.context['poemas'])

    assert respuesta.status_code == 200
    assert poema_publicado in poemas
    assert len(poemas) == 1


# Comprobar que un usuario sin sesión no acceda a sus dedicatorias
def test_impedir_listado_sin_sesion(client):
    respuesta = client.get(
        reverse('dedicatorias:listado')
    )

    assert respuesta.status_code == 302
    assert '/usuarios/login/' in respuesta.url


# Comprobar que un usuario no pueda cancelar la dedicatoria de otro
def test_impedir_cancelar_dedicatoria_de_otro_usuario(
    client, usuario, otro_usuario, franja_disponible
):
    client.force_login(usuario)

    dedicatoria = Dedicatoria.objects.create(
        usuario=otro_usuario,
        contenido='Dedicatoria privada',
        franja=franja_disponible,
        estado='programada'
    )

    respuesta = client.post(
        reverse(
            'dedicatorias:cancelar',
            args=[dedicatoria.id]
        )
    )

    dedicatoria.refresh_from_db()

    assert respuesta.status_code == 404
    assert dedicatoria.estado == 'programada'


# Comprobar que cada usuario consulte solamente sus dedicatorias
def test_listar_solo_dedicatorias_propias(
    client, usuario, otro_usuario, franja_disponible
):
    client.force_login(usuario)

    propia = Dedicatoria.objects.create(
        usuario=usuario,
        contenido='Mi dedicatoria',
        franja=franja_disponible
    )

    Dedicatoria.objects.create(
        usuario=otro_usuario,
        contenido='Dedicatoria de otro usuario',
        franja=franja_disponible
    )

    respuesta = client.get(
        reverse('dedicatorias:listado')
    )

    dedicatorias = list(respuesta.context['dedicatorias'])

    assert respuesta.status_code == 200
    assert propia in dedicatorias
    assert len(dedicatorias) == 1
