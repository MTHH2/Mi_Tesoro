from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import FranjaAgenda


# Mostrar las franjas horarias disponibles
@login_required
def listado(request):

    # Consultar las franjas disponibles desde la fecha actual
    franjas = FranjaAgenda.objects.filter(
        fecha__gte=timezone.localdate(),
        estado='disponible'
    ).order_by('fecha', 'hora_inicio')

    return render(request, 'agenda/listado.html', {
        'franjas': franjas
    })