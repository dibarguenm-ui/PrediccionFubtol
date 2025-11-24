from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit
from .models import Usuario


class RegistroForm(UserCreationForm):
    """Formulario de registro de usuarios"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico'})
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'})
    )
    telefono = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono (opcional)'})
    )
    fecha_nacimiento = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    equipo_favorito = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Equipo favorito (opcional)'})
    )

    class Meta:
        model = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'telefono', 'fecha_nacimiento', 'equipo_favorito', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('username', css_class='form-group col-md-6 mb-3'),
                Column('email', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('first_name', css_class='form-group col-md-6 mb-3'),
                Column('last_name', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('telefono', css_class='form-group col-md-6 mb-3'),
                Column('fecha_nacimiento', css_class='form-group col-md-6 mb-3'),
            ),
            'equipo_favorito',
            Row(
                Column('password1', css_class='form-group col-md-6 mb-3'),
                Column('password2', css_class='form-group col-md-6 mb-3'),
            ),
            Submit('submit', 'Registrarse', css_class='btn btn-primary w-100')
        )
        for field_name, field in self.fields.items():
            if field_name not in ['username', 'email', 'first_name', 'last_name', 'telefono', 'fecha_nacimiento', 'equipo_favorito']:
                field.widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        """Validar que el email sea único"""
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email.lower()).exists():
            raise forms.ValidationError('Este correo electrónico ya está registrado.')
        return email.lower()

    def clean_username(self):
        """Validar que el username tenga al menos 3 caracteres"""
        username = self.cleaned_data.get('username')
        if len(username) < 3:
            raise forms.ValidationError('El nombre de usuario debe tener al menos 3 caracteres.')
        return username


class PerfilForm(UserChangeForm):
    """Formulario de edición de perfil"""
    password = None  # No mostrar campo de contraseña en el formulario

    class Meta:
        model = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'telefono', 'fecha_nacimiento', 'equipo_favorito', 'foto_perfil', 'bio')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('username', css_class='form-group col-md-6 mb-3'),
                Column('email', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('first_name', css_class='form-group col-md-6 mb-3'),
                Column('last_name', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('telefono', css_class='form-group col-md-6 mb-3'),
                Column('fecha_nacimiento', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('equipo_favorito', css_class='form-group col-md-6 mb-3'),
            ),
            'bio',
            'foto_perfil',
            Submit('submit', 'Guardar Cambios', css_class='btn btn-primary')
        )
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})


class LoginForm(forms.Form):
    """Formulario de login"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Usuario o Email'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'})
    )
    recuerdame = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Recuérdame'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'username',
            'password',
            'recuerdame',
            Submit('submit', 'Iniciar Sesión', css_class='btn btn-primary w-100 mt-3')
        )

    def clean(self):
        """Validar credenciales"""
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if not username or not password:
            raise forms.ValidationError('Usuario/Email y contraseña son requeridos.')

        return cleaned_data


class CambiarContraseñaForm(forms.Form):
    """Formulario para cambiar contraseña"""
    contrasena_actual = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña actual'}),
        label='Contraseña actual'
    )
    contrasena_nueva = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Nueva contraseña'}),
        label='Nueva contraseña'
    )
    contrasena_nueva2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmar contraseña'}),
        label='Confirmar contraseña'
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'contrasena_actual',
            'contrasena_nueva',
            'contrasena_nueva2',
            Submit('submit', 'Cambiar Contraseña', css_class='btn btn-primary')
        )

    def clean_contrasena_actual(self):
        """Validar contraseña actual"""
        contrasena_actual = self.cleaned_data.get('contrasena_actual')
        if not self.user.check_password(contrasena_actual):
            raise forms.ValidationError('La contraseña actual es incorrecta.')
        return contrasena_actual

    def clean(self):
        """Validar que las nuevas contraseñas coincidan"""
        cleaned_data = super().clean()
        contrasena_nueva = cleaned_data.get('contrasena_nueva')
        contrasena_nueva2 = cleaned_data.get('contrasena_nueva2')

        if contrasena_nueva and contrasena_nueva2:
            if contrasena_nueva != contrasena_nueva2:
                raise forms.ValidationError('Las nuevas contraseñas no coinciden.')

        return cleaned_data
