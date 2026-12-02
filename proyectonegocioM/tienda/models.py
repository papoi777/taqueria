from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorías"


class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    # PROTECT: no se puede borrar una categoría que todavía tiene productos
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)  # True = disponible en el menú

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['nombre']


class Cliente(models.Model):
    nombre = models.CharField(max_length=200)
    email = models.EmailField()
    telefono = models.CharField(max_length=20)
    direccion = models.TextField()
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"


class Empleado(models.Model):
    nombre = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, blank=True)
    puesto = models.CharField(max_length=50, default='Mesero')
    turno = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"
        ordering = ['nombre']


class Mesa(models.Model):
    LIBRE = 'Libre'
    OCUPADA = 'Ocupada'
    ESTADOS = [(LIBRE, 'Libre'), (OCUPADA, 'Ocupada')]

    numero = models.PositiveIntegerField(unique=True)
    capacidad = models.PositiveIntegerField(default=4)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=LIBRE)
    empleado = models.ForeignKey(
        Empleado, null=True, blank=True, on_delete=models.SET_NULL, related_name='mesas'
    )

    def __str__(self):
        return "Mesa %s" % self.numero

    class Meta:
        verbose_name = "Mesa"
        verbose_name_plural = "Mesas"
        ordering = ['numero']


class Ingrediente(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    cantidad = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    unidad = models.CharField(max_length=20)
    minimo = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    @property
    def bajo(self):
        return self.cantidad <= self.minimo

    def __str__(self):
        return "%s (%s)" % (self.nombre, self.unidad)

    class Meta:
        verbose_name = "Ingrediente"
        verbose_name_plural = "Ingredientes"
        ordering = ['nombre']


class Receta(models.Model):
    """Cuánto de cada ingrediente gasta UNA unidad de un producto."""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='receta')
    ingrediente = models.ForeignKey(Ingrediente, on_delete=models.CASCADE, related_name='recetas')
    cantidad = models.DecimalField(max_digits=10, decimal_places=3)

    def __str__(self):
        return "%s - %s" % (self.producto, self.ingrediente)

    class Meta:
        verbose_name = "Ingrediente de receta"
        verbose_name_plural = "Recetas"
        constraints = [
            models.UniqueConstraint(fields=['producto', 'ingrediente'],
                                    name='receta_producto_ingrediente_unico'),
        ]


class Pedido(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=20, default='Pagado')
    cliente = models.ForeignKey(Cliente, null=True, blank=True, on_delete=models.SET_NULL)
    mesa = models.ForeignKey(Mesa, null=True, blank=True, on_delete=models.SET_NULL)
    empleado = models.ForeignKey(Empleado, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return "Pedido %s" % self.pk

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-fecha']


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    # PROTECT: un producto con ventas no se borra (márquelo como no disponible)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return "%s x %s" % (self.cantidad, self.producto)

    class Meta:
        verbose_name = "Detalle de pedido"
        verbose_name_plural = "Detalles de pedido"


class Pago(models.Model):
    APROBADO = 'Aprobado'
    PENDIENTE = 'Pendiente'
    ESTADOS = [(APROBADO, 'Aprobado'), (PENDIENTE, 'Pendiente')]
    METODOS = [('Efectivo', 'Efectivo'), ('Tarjeta', 'Tarjeta'), ('Transferencia', 'Transferencia')]

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='pagos')
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=30, choices=METODOS, default='Efectivo')
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=APROBADO)

    def __str__(self):
        return "Pago %s" % self.pk

    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"
        ordering = ['-fecha', '-id']
