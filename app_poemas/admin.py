from django.contrib import admin
from .models import Categoria, Poema, Favorito


# Administrar las categorías
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion')
    search_fields = ('nombre',)


# Administrar los poemas
@admin.register(Poema)
class PoemaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'estado', 'fecha_creacion')
    list_filter = ('estado', 'categoria')
    search_fields = ('titulo', 'contenido')


# Administrar los poemas favoritos
@admin.register(Favorito)
class FavoritoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'poema', 'fecha_creacion')
    search_fields = ('usuario__username', 'poema__titulo')