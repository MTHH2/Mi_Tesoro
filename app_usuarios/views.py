from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib import messages


# Comprobar si el usuario es administrador o superusuario
def es_administrador(usuario):
    return usuario.is_superuser or usuario.groups.filter(
        name='Administrador'
    ).exists()


# Mostrar el formulario de registro y registrar usuarios
def registro(request):

    if request.method == 'POST':

        # Obtener los datos del formulario
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Comprobar si el usuario ya existe
        if User.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe.')
            return redirect('usuarios:registro')

        # Registrar el usuario
        usuario = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Asignar el grupo Cliente al usuario
        grupo, creado = Group.objects.get_or_create(name='Cliente')
        usuario.groups.add(grupo)

        messages.success(request, 'Registro completado.')
        return redirect('usuarios:login')

    return render(request, 'usuarios/registro.html')


# Mostrar el formulario de inicio de sesión
def iniciar_sesion(request):

    if request.method == 'POST':

        # Obtener las credenciales
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Validar las credenciales
        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:

            # Iniciar la sesión
            login(request, usuario)
            return redirect('usuarios:inicio')

        messages.error(request, 'Credenciales incorrectas.')

    return render(request, 'usuarios/login.html')


# Cerrar la sesión del usuario
def cerrar_sesion(request):

    logout(request)
    return redirect('usuarios:login')


# Redirigir al panel según el rol del usuario
def inicio(request):

    # Validar si el usuario inició sesión
    if not request.user.is_authenticated:
        return redirect('usuarios:login')

    # Comprobar si pertenece al grupo Administrador
    # También se acepta al superusuario
    if es_administrador(request.user):
        return redirect('usuarios:panel_administrador')

    # Comprobar si pertenece al grupo Cliente
    if request.user.groups.filter(name='Cliente').exists():
        return redirect('usuarios:panel_cliente')

    return redirect('usuarios:login')


# Mostrar el panel del administrador
def panel_administrador(request):

    # Validar el acceso del administrador
    if not request.user.is_authenticated:
        return redirect('usuarios:login')

    if not es_administrador(request.user):
        return redirect('usuarios:inicio')

    return render(request, 'usuarios/panel_administrador.html')


# Mostrar el panel del cliente
def panel_cliente(request):

    # Validar el acceso del cliente
    if not request.user.is_authenticated:
        return redirect('usuarios:login')

    if not request.user.groups.filter(name='Cliente').exists():
        return redirect('usuarios:inicio')

    return render(request, 'usuarios/panel_cliente.html')