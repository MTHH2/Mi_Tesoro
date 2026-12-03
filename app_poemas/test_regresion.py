
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_regresion_carga_listado_poemas(client, usuario):
    # Iniciar sesión con un usuario de prueba
    client.force_login(usuario)

    # Consultar el listado de poemas
    respuesta = client.get(reverse("poemas:listado"))

    # Comprobar que la página cargue correctamente
    assert respuesta.status_code == 200
