from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Gorra
from django.core.exceptions import ValidationError


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='Usa tu correo como usuario', label='Correo electrónico')
    first_name = forms.CharField(required=False, label='Nombre')
    last_name = forms.CharField(required=False, label='Apellido')

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        # store email in both email and username (we'll use email as username)
        user.email = self.cleaned_data['email']
        user.username = self.cleaned_data['email']
        if commit:
            user.save()
        return user

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Este correo ya está registrado. Usa otro correo o inicia sesión.')
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # apply bootstrap classes to fields
        for field_name, field in self.fields.items():
            css_class = 'form-control'
            if field_name in ('password1', 'password2'):
                css_class = 'form-control'
            field.widget.attrs.update({'class': css_class})
        # Etiquetas y textos en español para los campos de contraseña
        if 'password1' in self.fields:
            self.fields['password1'].label = 'Contraseña'
            # reemplazar ayuda por texto en español (opcional)
            self.fields['password1'].help_text = 'Introduce una contraseña segura.'
        if 'password2' in self.fields:
            self.fields['password2'].label = 'Confirmar contraseña'
            self.fields['password2'].help_text = 'Vuelve a escribir la contraseña para confirmarla.'


class GorraForm(forms.ModelForm):
    class Meta:
        model = Gorra
        fields = ['nombre', 'descripcion', 'precio', 'stock']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add bootstrap classes to fields
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs.update({'class': 'form-control', 'rows': 3})
            else:
                field.widget.attrs.update({'class': 'form-control'})

        # allow image upload and optional imagen_url
        from django import forms as _forms
        self.fields['imagen'] = _forms.ImageField(required=False)
        self.fields['imagen'].widget.attrs.update({'class': 'form-control'})
        self.fields['imagen_url'] = _forms.CharField(required=False, help_text='Ruta estática (p.ej. img/gorra1.svg) en static/', max_length=255)
        self.fields['imagen_url'].widget.attrs.update({'class': 'form-control'})

    def clean_precio(self):
        precio = self.cleaned_data.get('precio')
        if precio is None:
            return precio
        try:
            if precio <= 0:
                raise ValidationError('El precio debe ser mayor que 0.')
        except TypeError:
            raise ValidationError('Precio inválido.')
        return precio

    def clean_imagen_url(self):
        url = self.cleaned_data.get('imagen_url')
        if url:
            url = url.strip()
            # allow relative static paths starting with img/ or http(s) URLs
            if not (url.startswith('img/') or url.startswith('http://') or url.startswith('https://')):
                raise ValidationError("La ruta de la imagen debe comenzar con 'img/' o ser una URL completa (http/https).")
        return url
