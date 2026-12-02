from django.contrib import admin
from .models import (Categoria, Cliente, DetallePedido, Empleado, Ingrediente,
                     Mesa, Pago, Pedido, Producto, Receta)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion')
    search_fields = ('nombre',)
    ordering = ('nombre',)


class RecetaInline(admin.TabularInline):
    model = Receta
    extra = 1


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'precio', 'categoria', 'activo', 'fecha_creacion')
    list_filter = ('activo', 'categoria', 'fecha_creacion')
    search_fields = ('nombre', 'descripcion')
    list_editable = ('precio', 'activo')
    ordering = ('nombre',)
    date_hierarchy = 'fecha_creacion'
    inlines = [RecetaInline]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'email', 'telefono', 'fecha_registro')
    search_fields = ('nombre', 'email')
    ordering = ('nombre',)
    date_hierarchy = 'fecha_registro'


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'puesto', 'turno', 'telefono')
    search_fields = ('nombre', 'puesto')


@admin.register(Mesa)
class MesaAdmin(admin.ModelAdmin):
    list_display = ('numero', 'capacidad', 'estado', 'empleado')
    list_filter = ('estado',)


@admin.register(Ingrediente)
class IngredienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'cantidad', 'unidad', 'minimo')
    search_fields = ('nombre',)


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'fecha', 'total', 'estado', 'mesa', 'empleado', 'cliente')
    list_filter = ('estado',)
    inlines = [DetallePedidoInline]


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('id', 'pedido', 'monto', 'metodo_pago', 'fecha', 'estado')
    list_filter = ('estado', 'metodo_pago')
