from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm, GorraForm
from .models import Gorra
import base64
from django.conf import settings
import os
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


def _interleave(items):
    """Devuelve una nueva lista intercalando primero-último para evitar repeticiones visuales."""
    items = list(items)
    res = []
    i, j = 0, len(items) - 1
    while i <= j:
        res.append(items[i])
        if i != j:
            res.append(items[j])
        i += 1
        j -= 1
    return res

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


def _apply_order(qs, order):
    if order == 'price_asc':
        return qs.order_by('precio', 'pk')
    if order == 'price_desc':
        return qs.order_by('-precio', 'pk')
    if order == 'created_desc':
        return qs.order_by('-creada')
    if order == 'name_desc':
        return qs.order_by('-nombre')
    if order == 'random':
        return qs.order_by('?')
    # default name asc
    return qs.order_by('nombre')

@login_required
def dashboard(request):
    order = request.GET.get('order', 'name_asc')
    qs = _apply_order(Gorra.objects.all(), order)
    items = list(qs)
    # si no es random, intercalar
    if order != 'random':
        items = _interleave(items)
    paginator = Paginator(items, 12)
    page = request.GET.get('page', 1)
    try:
        gorras = paginator.page(page)
    except PageNotAnInteger:
        gorras = paginator.page(1)
    except EmptyPage:
        gorras = paginator.page(paginator.num_pages)
    return render(request, 'dashboard.html', {'gorras': gorras, 'order': order})


@login_required
def gorra_list(request):
    q = request.GET.get('q', '').strip()
    order = request.GET.get('order', 'name_asc')
    gorras_qs = Gorra.objects.all()
    if q:
        gorras_qs = gorras_qs.filter(nombre__icontains=q)
    gorras_qs = _apply_order(gorras_qs, order)
    items = list(gorras_qs)
    if order != 'random':
        items = _interleave(items)
    paginator = Paginator(items, 12)
    page = request.GET.get('page', 1)
    try:
        gorras = paginator.page(page)
    except PageNotAnInteger:
        gorras = paginator.page(1)
    except EmptyPage:
        gorras = paginator.page(paginator.num_pages)
    return render(request, 'gorras/list.html', {'gorras': gorras, 'q': q, 'order': order})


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
