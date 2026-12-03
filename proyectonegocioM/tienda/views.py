import datetime
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, F, Max, Q, Sum
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import reportes
from .forms import (CategoriaForm, ClienteForm, EmpleadoForm, IngredienteForm,
                    ProductoForm, RecetaForm)
from .models import (Categoria, Cliente, DetallePedido, Empleado, FotoProducto,
                     Ingrediente, Mesa, Pago, Pedido, Producto, Receta)


# ---------- AYUDAS ----------
def _decimal(valor):
    """Convierte texto a Decimal >= 0. Devuelve None si no es un número válido."""
    try:
        d = Decimal(str(valor).strip().replace(',', '.'))
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() and d >= 0 else None


def _entero(valor, defecto, minimo, maximo):
    try:
        n = int(valor)
    except (TypeError, ValueError):
        return defecto
    return max(minimo, min(maximo, n))


def _items_pedido(request):
    """Lee el pedido guardado en la sesión. Devuelve (items, total)."""
    carrito = request.session.get('pedido', {})
    ids = [int(k) for k in carrito]
    productos = Producto.objects.filter(pk__in=ids, activo=True).in_bulk()
    items, total = [], Decimal('0')
    for clave, cantidad in carrito.items():
        producto = productos.get(int(clave))
        if producto is None:
            continue
        subtotal = producto.precio * int(cantidad)
        items.append({'producto': producto, 'cantidad': int(cantidad), 'subtotal': subtotal})
        total += subtotal
    return items, total


# ---------- INICIO ----------
def inicio(request):
    productos = (Producto.objects.filter(activo=True)
                 .select_related('categoria').order_by('categoria__nombre', 'nombre'))
    return render(request, 'tienda/inicio.html', {'productos': productos})


# ---------- DASHBOARD ----------
@login_required
def dashboard(request):
    hoy = timezone.localdate()
    aprobados = Pago.objects.filter(estado=Pago.APROBADO)

    context = {
        'ventas_hoy': aprobados.filter(fecha__date=hoy).aggregate(t=Sum('monto'))['t'] or 0,
        'ventas_totales': aprobados.aggregate(t=Sum('monto'))['t'] or 0,
        'pedidos_hoy': Pedido.objects.filter(fecha__date=hoy).count(),
        'mesas_ocupadas': Mesa.objects.filter(estado=Mesa.OCUPADA).count(),
        'total_mesas': Mesa.objects.count(),
        'total_productos': Producto.objects.filter(activo=True).count(),
        'total_empleados': Empleado.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'ingredientes_bajos': Ingrediente.objects.filter(cantidad__lte=F('minimo')),
        'mas_vendidos': (DetallePedido.objects.values('producto__nombre')
                         .annotate(total=Sum('cantidad')).order_by('-total')[:5]),
        'ultimos_pagos': Pago.objects.select_related('pedido__mesa')[:5],
        'por_categoria': Categoria.objects.annotate(num_productos=Count('producto')).order_by('-num_productos'),
    }
    return render(request, 'tienda/dashboard.html', context)


# ---------- CATEGORÍAS (CRUD) ----------
@login_required
def lista_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'tienda/categorias/lista.html', {'categorias': categorias})


@login_required
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada correctamente.')
            return redirect('lista_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'tienda/categorias/form.html', {'form': form, 'titulo': 'Crear Categoría'})


@login_required
def editar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada correctamente.')
            return redirect('lista_categorias')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'tienda/categorias/form.html', {'form': form, 'titulo': 'Editar Categoría'})


@login_required
def eliminar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        try:
            categoria.delete()
            messages.success(request, 'Categoría eliminada correctamente.')
        except ProtectedError:
            messages.error(request, 'No se puede eliminar: la categoría todavía tiene productos. '
                                    'Elimínelos o cámbielos de categoría primero.')
        return redirect('lista_categorias')
    return render(request, 'tienda/categorias/eliminar.html', {'categoria': categoria})


# ---------- PRODUCTOS (CRUD) ----------
@login_required
def lista_productos(request):
    productos = (Producto.objects.select_related('categoria')
                 .annotate(num_ingredientes=Count('receta')))
    return render(request, 'tienda/productos/lista.html', {'productos': productos})


@login_required
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save()
            messages.success(request, 'Producto creado. Ahora puede agregarle su receta.')
            return redirect('receta_producto', pk=producto.pk)
    else:
        form = ProductoForm()
    return render(request, 'tienda/productos/form.html', {'form': form, 'titulo': 'Crear Producto'})


@login_required
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('lista_productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'tienda/productos/form.html',
                  {'form': form, 'titulo': 'Editar Producto', 'producto': producto})


@login_required
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        try:
            producto.delete()
            messages.success(request, 'Producto eliminado correctamente.')
        except ProtectedError:
            messages.error(request, 'No se puede eliminar: el producto ya tiene ventas. '
                                    'Mejor márquelo como no disponible.')
        return redirect('lista_productos')
    return render(request, 'tienda/productos/eliminar.html', {'producto': producto})


def foto_producto(request, pk):
    """Entrega la foto del producto (pública: se ve también en el inicio sin sesión)."""
    foto = get_object_or_404(FotoProducto, producto_id=pk)
    respuesta = HttpResponse(bytes(foto.imagen), content_type='image/jpeg')
    # La URL lleva ?v=<versión>, así que al cambiar la foto el navegador la vuelve a pedir
    respuesta['Cache-Control'] = 'public, max-age=31536000, immutable'
    return respuesta


# ---------- RECETAS ----------
@login_required
def receta_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = RecetaForm(request.POST)
        if form.is_valid():
            Receta.objects.update_or_create(
                producto=producto,
                ingrediente=form.cleaned_data['ingrediente'],
                defaults={'cantidad': form.cleaned_data['cantidad']},
            )
            messages.success(request, 'Receta actualizada.')
            return redirect('receta_producto', pk=producto.pk)
    else:
        form = RecetaForm()
    receta = producto.receta.select_related('ingrediente')
    return render(request, 'tienda/receta.html', {'producto': producto, 'receta': receta, 'form': form})


@login_required
@require_POST
def quitar_receta(request, pk):
    item = get_object_or_404(Receta, pk=pk)
    producto_id = item.producto_id
    item.delete()
    messages.success(request, 'Ingrediente quitado de la receta.')
    return redirect('receta_producto', pk=producto_id)


# ---------- CLIENTES (CRUD) ----------
@login_required
def lista_clientes(request):
    clientes = Cliente.objects.all()
    return render(request, 'tienda/clientes/lista.html', {'clientes': clientes})


@login_required
def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado correctamente.')
            return redirect('lista_clientes')
    else:
        form = ClienteForm()
    return render(request, 'tienda/clientes/form.html', {'form': form, 'titulo': 'Crear Cliente'})


@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'tienda/clientes/form.html', {'form': form, 'titulo': 'Editar Cliente'})


@login_required
def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado correctamente.')
        return redirect('lista_clientes')
    return render(request, 'tienda/clientes/eliminar.html', {'cliente': cliente})


# ---------- EMPLEADOS (CRUD) ----------
@login_required
def lista_empleados(request):
    empleados = Empleado.objects.all()
    return render(request, 'tienda/empleados/lista.html', {'empleados': empleados})


@login_required
def crear_empleado(request):
    if request.method == 'POST':
        form = EmpleadoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado agregado correctamente.')
            return redirect('lista_empleados')
    else:
        form = EmpleadoForm()
    return render(request, 'tienda/_form.html',
                  {'form': form, 'titulo': 'Agregar Empleado', 'volver': 'lista_empleados'})


@login_required
def editar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        form = EmpleadoForm(request.POST, instance=empleado)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado actualizado correctamente.')
            return redirect('lista_empleados')
    else:
        form = EmpleadoForm(instance=empleado)
    return render(request, 'tienda/_form.html',
                  {'form': form, 'titulo': 'Editar Empleado', 'volver': 'lista_empleados'})


@login_required
def eliminar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        # Igual que en la app de escritorio: sus mesas quedan libres
        Mesa.objects.filter(empleado=empleado).update(empleado=None, estado=Mesa.LIBRE)
        empleado.delete()
        messages.success(request, 'Empleado eliminado correctamente.')
        return redirect('lista_empleados')
    return render(request, 'tienda/_eliminar.html', {
        'titulo': '¿Eliminar empleado?', 'objeto': empleado.nombre, 'volver': 'lista_empleados',
        'aviso': 'Las mesas que atendía quedarán libres.',
    })


# ---------- MESAS ----------
@login_required
def lista_mesas(request):
    mesas = Mesa.objects.select_related('empleado')
    empleados = Empleado.objects.all()
    return render(request, 'tienda/mesas.html', {'mesas': mesas, 'empleados': empleados})


@login_required
@require_POST
def agregar_mesa(request):
    capacidad = _entero(request.POST.get('capacidad'), 4, 1, 50)
    siguiente = (Mesa.objects.aggregate(m=Max('numero'))['m'] or 0) + 1
    Mesa.objects.create(numero=siguiente, capacidad=capacidad)
    messages.success(request, 'Mesa %s agregada.' % siguiente)
    return redirect('lista_mesas')


@login_required
@require_POST
def ocupar_mesa(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    empleado = Empleado.objects.filter(pk=_entero(request.POST.get('empleado'), 0, 0, 10**9)).first()
    if empleado is None:
        messages.warning(request, 'Elija el empleado que atiende la mesa.')
        return redirect('lista_mesas')
    mesa.estado = Mesa.OCUPADA
    mesa.empleado = empleado
    mesa.save(update_fields=['estado', 'empleado'])
    messages.success(request, 'Mesa %s ocupada. Atiende: %s.' % (mesa.numero, empleado.nombre))
    return redirect('lista_mesas')


@login_required
@require_POST
def liberar_mesa(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    mesa.estado = Mesa.LIBRE
    mesa.empleado = None
    mesa.save(update_fields=['estado', 'empleado'])
    messages.success(request, 'Mesa %s liberada.' % mesa.numero)
    return redirect('lista_mesas')


@login_required
@require_POST
def eliminar_mesa(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    if mesa.estado == Mesa.OCUPADA:
        messages.warning(request, 'No puede eliminar una mesa ocupada. Libérela primero.')
    else:
        mesa.delete()
        messages.success(request, 'Mesa eliminada.')
    return redirect('lista_mesas')


# ---------- STOCK DE INGREDIENTES ----------
@login_required
def lista_ingredientes(request):
    ingredientes = Ingrediente.objects.all()
    bajos = sum(1 for i in ingredientes if i.bajo)
    return render(request, 'tienda/ingredientes/lista.html', {'ingredientes': ingredientes, 'bajos': bajos})


@login_required
def crear_ingrediente(request):
    if request.method == 'POST':
        form = IngredienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ingrediente agregado correctamente.')
            return redirect('lista_ingredientes')
    else:
        form = IngredienteForm()
    return render(request, 'tienda/_form.html',
                  {'form': form, 'titulo': 'Agregar Ingrediente', 'volver': 'lista_ingredientes'})


@login_required
def editar_ingrediente(request, pk):
    ingrediente = get_object_or_404(Ingrediente, pk=pk)
    if request.method == 'POST':
        form = IngredienteForm(request.POST, instance=ingrediente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ingrediente actualizado correctamente.')
            return redirect('lista_ingredientes')
    else:
        form = IngredienteForm(instance=ingrediente)
    return render(request, 'tienda/_form.html',
                  {'form': form, 'titulo': 'Editar Ingrediente', 'volver': 'lista_ingredientes'})


@login_required
def eliminar_ingrediente(request, pk):
    ingrediente = get_object_or_404(Ingrediente, pk=pk)
    if request.method == 'POST':
        ingrediente.delete()
        messages.success(request, 'Ingrediente eliminado correctamente.')
        return redirect('lista_ingredientes')
    return render(request, 'tienda/_eliminar.html', {
        'titulo': '¿Eliminar ingrediente?', 'objeto': ingrediente.nombre, 'volver': 'lista_ingredientes',
        'aviso': 'También se quitará de las recetas que lo usan.',
    })


@login_required
@require_POST
def reabastecer(request, pk):
    mas = _decimal(request.POST.get('sumar'))
    if not mas:
        messages.error(request, 'Escriba una cantidad mayor a 0 para sumar.')
        return redirect('lista_ingredientes')
    Ingrediente.objects.filter(pk=pk).update(cantidad=F('cantidad') + mas)
    messages.success(request, 'Stock actualizado.')
    return redirect('lista_ingredientes')


# ---------- MENÚ Y PEDIDO ----------
@login_required
def menu(request):
    productos = (Producto.objects.filter(activo=True)
                 .select_related('categoria').order_by('categoria__nombre', 'nombre'))
    items, total = _items_pedido(request)
    return render(request, 'tienda/menu.html', {
        'productos': productos,
        'num_items': sum(i['cantidad'] for i in items),
        'total': total,
    })


@login_required
@require_POST
def agregar_pedido(request, pk):
    producto = get_object_or_404(Producto, pk=pk, activo=True)
    cantidad = _entero(request.POST.get('cantidad'), 0, 0, 50)
    if cantidad < 1:
        messages.error(request, 'La cantidad debe estar entre 1 y 50.')
        return redirect('menu')
    carrito = dict(request.session.get('pedido', {}))
    clave = str(producto.pk)
    carrito[clave] = min(int(carrito.get(clave, 0)) + cantidad, 99)
    request.session['pedido'] = carrito
    messages.success(request, 'Se agregó %s × %s al pedido.' % (cantidad, producto.nombre))
    return redirect('menu')


@login_required
@require_POST
def quitar_item(request, pk):
    carrito = dict(request.session.get('pedido', {}))
    carrito.pop(str(pk), None)
    request.session['pedido'] = carrito
    return redirect('pago')


@login_required
@require_POST
def vaciar_pedido(request):
    request.session['pedido'] = {}
    return redirect('pago')


# ---------- PAGO ----------
class ErrorCobro(Exception):
    pass


@login_required
def pago(request):
    items, total = _items_pedido(request)
    return render(request, 'tienda/pago.html', {
        'items': items,
        'total': total,
        'mesas': Mesa.objects.filter(estado=Mesa.OCUPADA).select_related('empleado'),
        'clientes': Cliente.objects.order_by('nombre'),
        'metodos': Pago.METODOS,
    })


@login_required
@require_POST
def cobrar(request):
    items, total = _items_pedido(request)
    if not items:
        messages.warning(request, 'No hay nada en el pedido.')
        return redirect('pago')

    mesa_id = _entero(request.POST.get('mesa'), 0, 0, 10**9)
    if not mesa_id:
        messages.warning(request, 'Elija una mesa ocupada (ocúpela primero en Mesas).')
        return redirect('pago')

    metodo = request.POST.get('metodo_pago', 'Efectivo')
    if metodo not in dict(Pago.METODOS):
        metodo = 'Efectivo'

    efectivo = None
    if metodo == 'Efectivo':
        efectivo = _decimal(request.POST.get('efectivo'))
        if efectivo is None:
            messages.error(request, 'Escriba el efectivo recibido.')
            return redirect('pago')
        if efectivo < total:
            messages.error(request, 'No alcanza el dinero.')
            return redirect('pago')

    cliente = Cliente.objects.filter(pk=_entero(request.POST.get('cliente'), 0, 0, 10**9)).first()
    aprobado = metodo != 'Transferencia'  # la transferencia queda pendiente hasta aprobarla

    try:
        with transaction.atomic():
            mesa = Mesa.objects.select_for_update().filter(pk=mesa_id, estado=Mesa.OCUPADA).first()
            if mesa is None:
                raise ErrorCobro('La mesa ya no está ocupada. Elija otra.')

            # Ingredientes que gasta el pedido (según la receta de cada producto)
            necesario = {}
            for item in items:
                for r in Receta.objects.filter(producto=item['producto']):
                    gasto = r.cantidad * item['cantidad']
                    necesario[r.ingrediente_id] = necesario.get(r.ingrediente_id, Decimal('0')) + gasto

            ingredientes = {i.pk: i for i in Ingrediente.objects.select_for_update().filter(pk__in=necesario)}
            for ing_id, gasto in necesario.items():
                if ingredientes[ing_id].cantidad < gasto:
                    raise ErrorCobro('Ya no hay suficiente: %s' % ingredientes[ing_id].nombre)

            pedido = Pedido.objects.create(
                total=total, estado='Pagado' if aprobado else 'Por confirmar',
                cliente=cliente, mesa=mesa, empleado=mesa.empleado,
            )
            DetallePedido.objects.bulk_create([
                DetallePedido(pedido=pedido, producto=i['producto'], cantidad=i['cantidad'],
                              precio_unitario=i['producto'].precio)
                for i in items
            ])
            Pago.objects.create(
                pedido=pedido, monto=total, metodo_pago=metodo,
                estado=Pago.APROBADO if aprobado else Pago.PENDIENTE,
            )
            for ing_id, gasto in necesario.items():
                Ingrediente.objects.filter(pk=ing_id).update(cantidad=F('cantidad') - gasto)

            # La mesa queda libre al pagar
            mesa.estado = Mesa.LIBRE
            mesa.empleado = None
            mesa.save(update_fields=['estado', 'empleado'])
    except ErrorCobro as e:
        messages.error(request, str(e))
        return redirect('pago')

    request.session['pedido'] = {}
    if efectivo is not None:
        messages.success(request, 'Pago registrado. Total: $%.2f · Efectivo: $%.2f · Cambio: $%.2f. ¡Gracias por su compra!'
                         % (total, efectivo, efectivo - total))
    elif aprobado:
        messages.success(request, 'Pago con %s registrado. Total: $%.2f.' % (metodo.lower(), total))
    else:
        messages.success(request, 'Venta registrada. Total: $%.2f. El pago queda pendiente de aprobar '
                                  'en Registro de pagos.' % total)
    return redirect('pago')


# ---------- REGISTRO DE PAGOS ----------
def _fecha(valor):
    try:
        return datetime.date.fromisoformat(valor)
    except (TypeError, ValueError):
        return None


def _pagos_filtrados(request):
    pagos = Pago.objects.select_related('pedido__mesa')
    q = request.GET.get('q', '').strip()
    estado = request.GET.get('estado', '')
    desde = _fecha(request.GET.get('desde'))
    hasta = _fecha(request.GET.get('hasta'))

    if q:
        if q.isascii() and q.isdigit():
            pagos = pagos.filter(Q(pk=int(q)) | Q(pedido_id=int(q)))
        else:
            pagos = pagos.filter(metodo_pago__icontains=q)
    if estado in (Pago.APROBADO, Pago.PENDIENTE):
        pagos = pagos.filter(estado=estado)
    if desde:
        pagos = pagos.filter(fecha__date__gte=desde)
    if hasta:
        pagos = pagos.filter(fecha__date__lte=hasta)

    filtros = {'q': q, 'estado': estado,
               'desde': desde.isoformat() if desde else '',
               'hasta': hasta.isoformat() if hasta else ''}
    return pagos, filtros


@login_required
def lista_pagos(request):
    pagos, filtros = _pagos_filtrados(request)
    total_aprobado = pagos.filter(estado=Pago.APROBADO).aggregate(t=Sum('monto'))['t'] or 0
    return render(request, 'tienda/pagos/lista.html', {
        'pagos': pagos, 'filtros': filtros, 'total_aprobado': total_aprobado,
        'querystring': request.GET.urlencode(),
    })


@login_required
@require_POST
def aprobar_pago(request, pk):
    pago_obj = get_object_or_404(Pago, pk=pk)
    pago_obj.estado = Pago.APROBADO
    pago_obj.save(update_fields=['estado'])
    Pedido.objects.filter(pk=pago_obj.pedido_id).update(estado='Pagado')
    messages.success(request, 'Pago %s aprobado.' % pago_obj.pk)
    return redirect('lista_pagos')


@login_required
@require_POST
def eliminar_pago(request, pk):
    pago_obj = get_object_or_404(Pago, pk=pk)
    pago_obj.delete()
    messages.success(request, 'Pago eliminado.')
    return redirect('lista_pagos')


COLUMNAS_PAGOS = ['Código', 'Pedido', 'Mesa', 'Monto', 'Método de pago', 'Fecha', 'Estado']


def _filas_pagos(pagos):
    filas = []
    for p in pagos:
        mesa = p.pedido.mesa.numero if p.pedido.mesa_id else '-'
        fecha = timezone.localtime(p.fecha).strftime('%d/%m/%Y %H:%M')
        filas.append([p.pk, p.pedido_id, mesa, float(p.monto), p.metodo_pago, fecha, p.estado])
    return filas


@login_required
def exportar_pagos_excel(request):
    pagos, _ = _pagos_filtrados(request)
    contenido = reportes.excel_bytes('Registro de pagos', COLUMNAS_PAGOS, _filas_pagos(pagos))
    respuesta = HttpResponse(
        contenido, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = 'attachment; filename="reporte_pagos.xlsx"'
    return respuesta


@login_required
def exportar_pagos_pdf(request):
    pagos, _ = _pagos_filtrados(request)
    total = pagos.filter(estado=Pago.APROBADO).aggregate(t=Sum('monto'))['t'] or 0
    contenido = reportes.pdf_bytes('Reporte de pagos', COLUMNAS_PAGOS, _filas_pagos(pagos),
                                   resumen='Total aprobado: $%.2f' % total)
    respuesta = HttpResponse(contenido, content_type='application/pdf')
    respuesta['Content-Disposition'] = 'attachment; filename="reporte_pagos.pdf"'
    return respuesta
