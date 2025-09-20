from django.shortcuts import render, redirect, get_object_or_404
from .models import Tarea, Producto
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def index(request):
    tareas = Tarea.objects.all().order_by('-fecha_creacion')
    return render(request, 'miapp/index.html', {'tareas': tareas})

@login_required
def crear_tarea(request):
    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        Tarea.objects.create(titulo=titulo, descripcion=descripcion)
        return redirect('index')
    return render(request, 'miapp/crear_tarea.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember = request.POST.get('remember')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            
            # Configurar la duración de la sesión si se seleccionó "recordar sesión"
            if remember:
                # Establecer la sesión para que dure 2 semanas
                request.session.set_expiry(1209600)
            else:
                # Sesión estándar (se cierra al cerrar el navegador)
                request.session.set_expiry(0)
                
            return redirect('index')
        else:
            return render(request, 'miapp/login.html', {'error_message': 'Usuario o contraseña incorrectos'})
    return render(request, 'miapp/login.html')

def registro_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            return render(request, 'miapp/registro.html', {'error_message': 'Las contraseñas no coinciden'})
        
        if User.objects.filter(username=username).exists():
            return render(request, 'miapp/registro.html', {'error_message': 'El nombre de usuario ya existe'})
            
        if User.objects.filter(email=email).exists():
            return render(request, 'miapp/registro.html', {'error_message': 'El correo electrónico ya está registrado'})
        
        user = User.objects.create_user(username=username, email=email, password=password1)
        login(request, user)
        return redirect('index')
    
    return render(request, 'miapp/registro.html')

@login_required
def perfil_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        user = request.user
        
        # Verificar si el correo electrónico ha cambiado
        if email != user.email:
            if User.objects.filter(email=email).exclude(id=user.id).exists():
                messages.error(request, 'El correo electrónico ya está en uso por otro usuario.')
                return redirect('perfil')
            user.email = email
        
        # Verificar si se está intentando cambiar la contraseña
        if new_password:
            # Verificar que la contraseña actual sea correcta
            if not user.check_password(current_password):
                messages.error(request, 'La contraseña actual es incorrecta.')
                return redirect('perfil')
            
            # Verificar que las nuevas contraseñas coincidan
            if new_password != confirm_password:
                messages.error(request, 'Las nuevas contraseñas no coinciden.')
                return redirect('perfil')
            
            # Cambiar la contraseña
            user.set_password(new_password)
            
        # Guardar los cambios
        user.save()
        
        # Actualizar la sesión para evitar desconexión al cambiar la contraseña
        if new_password:
            update_session_auth_hash(request, user)
            
        messages.success(request, 'Perfil actualizado correctamente.')
        return redirect('perfil')
    
    return render(request, 'miapp/perfil.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def listar_productos(request):
    productos = Producto.objects.all().order_by('-fecha_creacion')
    return render(request, 'miapp/productos.html', {'productos': productos})

@login_required
def crear_producto(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        descripcion = request.POST.get('descripcion')
        precio = request.POST.get('precio')
        stock = request.POST.get('stock')
        imagen = request.POST.get('imagen')
        
        Producto.objects.create(
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            stock=stock,
            imagen=imagen
        )
        return redirect('listar_productos')
    
    return render(request, 'miapp/crear_producto.html')
