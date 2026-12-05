import mimetypes

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.http import FileResponse, Http404

from .models import Carta
from .forms import CartaForm


# Mostrar las cartas
@login_required
def listado(request):

    cartas = Carta.objects.all()

    return render(request, 'cartas/listado.html', {
        'cartas': cartas
    })


# Mostrar la imagen de una carta solo a usuarios con sesión
@login_required
def imagen(request, carta_id):

    carta = get_object_or_404(Carta, id=carta_id)

    # Abrir el archivo guardado
    try:
        archivo = carta.imagen.open('rb')
    except FileNotFoundError:
        raise Http404

    tipo, codificacion = mimetypes.guess_type(carta.imagen.name)

    return FileResponse(archivo, content_type=tipo or 'image/jpeg')


# Subir una carta nueva
@login_required
@permission_required('app_cartas.add_carta', raise_exception=True)
def subir(request):

    if request.method == 'POST':
        formulario = CartaForm(request.POST, request.FILES)

        if formulario.is_valid():

            # Guardar la carta con el usuario que la subió
            carta = formulario.save(commit=False)
            carta.subida_por = request.user
            carta.save()

            messages.success(request, 'Carta subida correctamente.')
            return redirect('cartas:listado')

    else:
        formulario = CartaForm()

    return render(request, 'cartas/formulario.html', {
        'formulario': formulario,
        'titulo_pagina': 'Subir carta'
    })


# Editar o reemplazar la imagen de una carta
@login_required
@permission_required('app_cartas.change_carta', raise_exception=True)
def editar(request, carta_id):

    carta = get_object_or_404(Carta, id=carta_id)
    imagen_anterior = carta.imagen.name

    if request.method == 'POST':
        formulario = CartaForm(request.POST, request.FILES, instance=carta)

        if formulario.is_valid():
            carta = formulario.save()

            # Borrar el archivo anterior si se reemplazó la imagen
            if imagen_anterior and imagen_anterior != carta.imagen.name:
                carta.imagen.storage.delete(imagen_anterior)

            messages.success(request, 'Carta actualizada correctamente.')
            return redirect('cartas:listado')

    else:
        formulario = CartaForm(instance=carta)

    return render(request, 'cartas/formulario.html', {
        'formulario': formulario,
        'titulo_pagina': 'Editar carta',
        'carta': carta
    })


# Eliminar una carta
@login_required
@permission_required('app_cartas.delete_carta', raise_exception=True)
def eliminar(request, carta_id):

    carta = get_object_or_404(Carta, id=carta_id)

    if request.method == 'POST':

        # Borrar el archivo y el registro
        carta.imagen.delete(save=False)
        carta.delete()

        messages.success(request, 'Carta eliminada correctamente.')
        return redirect('cartas:listado')

    return render(request, 'cartas/confirmar_eliminar.html', {
        'carta': carta
    })
