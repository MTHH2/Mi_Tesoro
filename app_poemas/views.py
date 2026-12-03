from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Poema, Categoria, Favorito


# Mostrar los poemas publicados
@login_required
def listado(request):

    # Consultar los poemas publicados
    poemas = Poema.objects.filter(estado='publicado')
    categorias = Categoria.objects.all()

    # Consultar los poemas favoritos del usuario
    favoritos = Favorito.objects.filter(
        usuario=request.user
    ).values_list('poema_id', flat=True)

    return render(request, 'poemas/listado.html', {
        'poemas': poemas,
        'categorias': categorias,
        'favoritos': favoritos
    })


# Filtrar los poemas por categoría
@login_required
def por_categoria(request, categoria_id):

    # Consultar la categoría seleccionada
    categoria = Categoria.objects.get(id=categoria_id)

    # Consultar los poemas publicados de la categoría
    poemas = Poema.objects.filter(
        categoria=categoria,
        estado='publicado'
    )

    return render(request, 'poemas/listado.html', {
        'poemas': poemas,
        'categoria_actual': categoria
    })


# Agregar o quitar un poema de favoritos
@login_required
def cambiar_favorito(request, poema_id):

    if request.method == 'POST':

        # Buscar el poema seleccionado
        poema = Poema.objects.get(
            id=poema_id,
            estado='publicado'
        )

        # Consultar si el poema ya es favorito
        favorito = Favorito.objects.filter(
            usuario=request.user,
            poema=poema
        )

        # Quitar el favorito si ya existe
        if favorito.exists():
            favorito.delete()

        # Agregar el poema a favoritos
        else:
            Favorito.objects.create(
                usuario=request.user,
                poema=poema
            )

    return redirect('poemas:listado')