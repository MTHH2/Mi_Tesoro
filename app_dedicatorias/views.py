from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.utils import timezone

from .models import Dedicatoria
from app_agenda.models import FranjaAgenda, Reserva


@login_required
def listado(request):
    dedicatorias = Dedicatoria.objects.filter(
        usuario=request.user
    ).order_by('-fecha_creacion')

    return render(request, 'dedicatorias/listado.html', {
        'dedicatorias': dedicatorias
    })


@login_required
def registrar(request):
    franjas = FranjaAgenda.objects.filter(
        fecha__gte=timezone.localdate(),
        estado='disponible'
    ).order_by('fecha', 'hora_inicio')

    if request.method == 'POST':
        contenido = request.POST.get('contenido')
        franja_id = request.POST.get('franja')

        if not contenido or not franja_id:
            messages.error(request, 'Completar todos los campos.')
            return redirect('dedicatorias:registrar')

        franja = get_object_or_404(
            FranjaAgenda,
            id=franja_id,
            estado='disponible'
        )

        if franja.fecha < timezone.localdate():
            messages.error(request, 'No se permiten reservas en fechas pasadas.')
            return redirect('dedicatorias:registrar')

        try:
            with transaction.atomic():
                # Registrar la reserva de la franja
                Reserva.objects.create(
                    usuario=request.user,
                    franja=franja
                )

                # Registrar la dedicatoria
                Dedicatoria.objects.create(
                    usuario=request.user,
                    contenido=contenido,
                    franja=franja,
                    estado='programada'
                )

                # Marcar la franja como ocupada
                franja.estado = 'llena'
                franja.save()

            messages.success(request, 'Dedicatoria reservada correctamente.')
            return redirect('dedicatorias:listado')

        except IntegrityError:
            messages.error(request, 'Esta franja ya tiene una reserva.')
            return redirect('dedicatorias:registrar')

    return render(request, 'dedicatorias/registrar.html', {
        'franjas': franjas
    })


@login_required
def cancelar(request, dedicatoria_id):
    if request.method == 'POST':
        dedicatoria = get_object_or_404(
            Dedicatoria,
            id=dedicatoria_id,
            usuario=request.user
        )

        if dedicatoria.estado != 'cancelada':
            dedicatoria.estado = 'cancelada'
            dedicatoria.save()

            # Cancelar la reserva relacionada
            Reserva.objects.filter(
                usuario=request.user,
                franja=dedicatoria.franja,
                estado__in=['pendiente', 'confirmada']
            ).update(estado='cancelada')

            # Liberar nuevamente la franja
            dedicatoria.franja.estado = 'disponible'
            dedicatoria.franja.save()

            messages.success(request, 'Reserva cancelada correctamente.')

    return redirect('dedicatorias:listado')