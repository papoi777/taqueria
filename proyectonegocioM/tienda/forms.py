from decimal import Decimal

from django import forms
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
