
# Prueba de regresión - Mi Tesoro

## Problema detectado

Durante el desarrollo se presentó un error `TemplateDoesNotExist: base.html` al intentar cargar el listado de poemas. El problema se produjo porque las plantillas buscaban una plantilla base con una ruta incorrecta.

## Prueba implementada

Se creó la prueba `test_regresion_carga_listado_poemas`, ubicada en `app_poemas/test_regresion.py`.

La prueba inicia sesión con un usuario de prueba, solicita el listado de poemas y comprueba que el servidor responda con el código HTTP 200.

## Resultado esperado

La página debe cargar correctamente sin generar errores relacionados con la plantilla base.

## Importancia

Esta prueba permite detectar si una modificación futura rompe nuevamente la carga de la plantilla del listado de poemas.
