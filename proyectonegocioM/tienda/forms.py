from decimal import Decimal

from django import forms
from . import fotos
from .models import Categoria, Producto, Cliente, Empleado, Ingrediente


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la categoría'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripción (opcional)'}),
        }


class ProductoForm(forms.ModelForm):
    foto = forms.ImageField(
        required=False, label='Foto (opcional)',
        help_text='Súbela desde tu celular o computadora; se ajusta y se comprime sola.',
        widget=forms.FileInput(attrs={'accept': 'image/*'}),
    )
    quitar_foto = forms.BooleanField(required=False, label='Quitar la foto actual')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._foto_bytes = None
        # Solo tiene sentido "quitar foto" si el producto ya tiene una
        if not (self.instance.pk and self.instance.foto_version):
            self.fields.pop('quitar_foto')

    def clean_foto(self):
        archivo = self.cleaned_data.get('foto')
        if archivo:
            if archivo.size > 15 * 1024 * 1024:
                raise forms.ValidationError('La foto pesa más de 15 MB.')
            try:
                self._foto_bytes = fotos.procesar(archivo)
            except Exception:
                raise forms.ValidationError('No se pudo leer la imagen. Prueba con otra foto (JPG o PNG).')
        return archivo

    def save(self, commit=True):
        producto = super().save(commit=commit)
        if commit:
            if self._foto_bytes:
                fotos.guardar(producto, self._foto_bytes)
            elif self.cleaned_data.get('quitar_foto'):
                fotos.quitar(producto)
        return producto

    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio', 'categoria', 'activo']
        labels = {'activo': 'Disponible en el menú'}
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'email', 'telefono', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ['nombre', 'puesto', 'turno', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'puesto': forms.TextInput(attrs={'class': 'form-control'}),
            'turno': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Matutino'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
        }


class IngredienteForm(forms.ModelForm):
    class Meta:
        model = Ingrediente
        fields = ['nombre', 'cantidad', 'unidad', 'minimo']
        labels = {'minimo': 'Mínimo (aviso de stock bajo)'}
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': '0'}),
            'unidad': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'kg, pzas, lt...'}),
            'minimo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': '0'}),
        }


class RecetaForm(forms.Form):
    ingrediente = forms.ModelChoiceField(
        queryset=Ingrediente.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    cantidad = forms.DecimalField(
        label='Cantidad que gasta cada unidad',
        min_value=Decimal('0.001'), max_digits=10, decimal_places=3,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': '0'}),
    )
