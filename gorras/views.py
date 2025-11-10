from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm, GorraForm
from .models import Gorra
import base64
from django.conf import settings
import os


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # auto-login after registration
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(request, username=user.username, password=raw_password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenido, {user.first_name or user.username}!')
                return redirect('dashboard')
            else:
                messages.success(request, 'Registro exitoso. Por favor inicia sesión.')
                return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            # welcome message shown on dashboard via messages framework
            messages.success(request, f'Bienvenido, {user.first_name or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Credenciales inválidas')
    return render(request, 'registration/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión. Por favor, inicia sesión si deseas volver.')
    return redirect('login')


@login_required
def dashboard(request):
    # bienvenida
    gorras = Gorra.objects.all().order_by('-creada')  # Ordenar por fecha de creación, más recientes primero
    return render(request, 'dashboard.html', {'gorras': gorras})


@login_required
def gorra_list(request):
    gorras = Gorra.objects.all()
    return render(request, 'gorras/list.html', {'gorras': gorras})


@login_required
def gorra_detail(request, pk):
    gorra = get_object_or_404(Gorra, pk=pk)
    return render(request, 'gorras/detail.html', {'gorra': gorra})


@login_required
def gorra_create(request):
    if request.method == 'POST':
        form = GorraForm(request.POST, request.FILES)
        if form.is_valid():
            g = form.save(commit=False)
            # handle optional uploaded image
            uploaded = form.cleaned_data.get('imagen')
            if uploaded:
                # save file to ImageField as well
                g.imagen = uploaded
                try:
                    uploaded.seek(0)
                    data = uploaded.read()
                    g.imagen_blob = base64.b64encode(data).decode('ascii')
                    g.imagen_mime = getattr(uploaded, 'content_type', 'application/octet-stream')
                except Exception:
                    # on any error, leave blob empty but keep ImageField
                    pass
            if form.cleaned_data.get('imagen_url'):
                g.imagen_url = form.cleaned_data.get('imagen_url')
            g.save()
            messages.success(request, 'Gorra creada correctamente.')
            return redirect('gorra_list')
    else:
        form = GorraForm()
    return render(request, 'gorras/form.html', {'form': form, 'accion': 'Crear'})


@login_required
def gorra_update(request, pk):
    gorra = get_object_or_404(Gorra, pk=pk)
    if request.method == 'POST':
        form = GorraForm(request.POST, request.FILES, instance=gorra)
        if form.is_valid():
            g = form.save(commit=False)
            uploaded = form.cleaned_data.get('imagen')
            if uploaded:
                g.imagen = uploaded
                try:
                    uploaded.seek(0)
                    data = uploaded.read()
                    g.imagen_blob = base64.b64encode(data).decode('ascii')
                    g.imagen_mime = getattr(uploaded, 'content_type', 'application/octet-stream')
                except Exception:
                    pass
            if form.cleaned_data.get('imagen_url'):
                g.imagen_url = form.cleaned_data.get('imagen_url')
            g.save()
            messages.success(request, 'Gorra actualizada correctamente.')
            return redirect('gorra_list')
    else:
        form = GorraForm(instance=gorra)
    return render(request, 'gorras/form.html', {'form': form, 'accion': 'Actualizar'})


@login_required
def gorra_delete(request, pk):
    gorra = get_object_or_404(Gorra, pk=pk)
    if request.method == 'POST':
        gorra.delete()
        messages.success(request, 'Gorra eliminada.')
        return redirect('gorra_list')
    return render(request, 'gorras/confirm_delete.html', {'gorra': gorra})
