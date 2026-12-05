from django.conf import settings
from django.utils.cache import add_never_cache_headers


# Evitar que el navegador guarde páginas privadas en la caché
class SinCachePrivadoMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Dejar los archivos estáticos con su caché normal
        if request.path.startswith(settings.STATIC_URL):
            return response

        # Indicar al navegador que no guarde la respuesta
        add_never_cache_headers(response)
        return response
