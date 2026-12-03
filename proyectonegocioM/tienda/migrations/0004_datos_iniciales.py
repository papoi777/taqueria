from decimal import Decimal

from django.db import migrations

D = Decimal

CATEGORIAS = [
    ("Tacos", "Tacos de la casa"),
    ("Bebidas", "Refrescos y bebidas"),
]

PRODUCTOS = [
    ("Pastor", "Carne de cerdo con piña, cebolla y cilantro", D("18.00"), "Tacos"),
    ("Suadero", "Suadero doradito con cebolla y cilantro", D("20.00"), "Tacos"),
    ("Campechano", "Suadero y bistec juntos con cebolla y cilantro", D("22.00"), "Tacos"),
    ("Bistec", "Bistec de res con cebolla y cilantro", D("25.00"), "Tacos"),
    ("Refresco", "Refresco de botella bien frio", D("20.00"), "Bebidas"),
]

INGREDIENTES = [
    ("Tortilla", D("287.00"), "pzas", D("50.00")),
    ("Carne de pastor", D("3920.00"), "g", D("500.00")),
    ("Suadero", D("2840.00"), "g", D("500.00")),
    ("Bistec", D("2955.00"), "g", D("500.00")),
    ("Piña", D("1470.00"), "g", D("200.00")),
    ("Cebolla", D("1396.00"), "g", D("200.00")),
    ("Cilantro", D("748.00"), "g", D("100.00")),
    ("Salsa", D("1870.00"), "ml", D("300.00")),
    ("Refresco", D("41.00"), "pzas", D("12.00")),
]

RECETAS = {
    "Pastor": [("Tortilla", "1"), ("Carne de pastor", "40"), ("Piña", "15"),
               ("Cebolla", "8"), ("Cilantro", "4"), ("Salsa", "10")],
    "Suadero": [("Tortilla", "1"), ("Suadero", "40"), ("Cebolla", "8"),
                ("Cilantro", "4"), ("Salsa", "10")],
    "Campechano": [("Tortilla", "1"), ("Suadero", "20"), ("Bistec", "20"),
                   ("Cebolla", "8"), ("Cilantro", "4"), ("Salsa", "10")],
    "Bistec": [("Tortilla", "1"), ("Bistec", "45"), ("Cebolla", "8"),
               ("Cilantro", "4"), ("Salsa", "10")],
    "Refresco": [("Refresco", "1")],
}


EMPLEADOS = [
    ("Mane", "555-1234", "Mesero", "Vespertino"),
    ("Erick", "555-5678", "Cajero", "Completo"),
]


MESAS = [(1, 4), (2, 2), (3, 6)]

CLIENTES = [("juan de dios", "5555443322")]


def cargar(apps, schema_editor):
    Categoria = apps.get_model("tienda", "Categoria")
    Producto = apps.get_model("tienda", "Producto")
    Ingrediente = apps.get_model("tienda", "Ingrediente")
    Receta = apps.get_model("tienda", "Receta")
    Empleado = apps.get_model("tienda", "Empleado")
    Mesa = apps.get_model("tienda", "Mesa")
    Cliente = apps.get_model("tienda", "Cliente")

    categorias = {}
    if not Producto.objects.exists():
        for nombre, descripcion in CATEGORIAS:
            categorias[nombre] = Categoria.objects.get_or_create(
                nombre=nombre, defaults={"descripcion": descripcion})[0]
        for nombre, descripcion, precio, categoria in PRODUCTOS:
            Producto.objects.create(nombre=nombre, descripcion=descripcion, precio=precio,
                                    categoria=categorias[categoria], activo=True)

    if not Ingrediente.objects.exists():
        for nombre, cantidad, unidad, minimo in INGREDIENTES:
            Ingrediente.objects.create(nombre=nombre, cantidad=cantidad, unidad=unidad, minimo=minimo)

    if not Receta.objects.exists():
        for producto, items in RECETAS.items():
            p = Producto.objects.filter(nombre=producto).first()
            if p is None:
                continue
            for ingrediente, cantidad in items:
                i = Ingrediente.objects.filter(nombre=ingrediente).first()
                if i is not None:
                    Receta.objects.create(producto=p, ingrediente=i, cantidad=D(cantidad))

    if not Empleado.objects.exists():
        for nombre, telefono, puesto, turno in EMPLEADOS:
            Empleado.objects.create(nombre=nombre, telefono=telefono, puesto=puesto, turno=turno)

    if not Mesa.objects.exists():
        for numero, capacidad in MESAS:
            Mesa.objects.create(numero=numero, capacidad=capacidad, estado="Libre")

    if not Cliente.objects.exists():
        for nombre, telefono in CLIENTES:
            Cliente.objects.create(nombre=nombre, telefono=telefono, email="", direccion="")


class Migration(migrations.Migration):

    dependencies = [
        ("tienda", "0003_fotos"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
