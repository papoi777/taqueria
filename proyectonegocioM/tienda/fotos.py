"""Manejo de fotos de productos: se reducen y se guardan en la base de datos."""
import io
import time

from PIL import Image, ImageOps

MAX_LADO = 900  # píxeles del lado más largo


def procesar(archivo):
    """Recibe la foto subida y devuelve bytes JPEG ligeros y con la orientación correcta."""
    archivo.seek(0)
    imagen = ImageOps.exif_transpose(Image.open(archivo))  # arregla fotos del celular giradas
    if imagen.mode in ('RGBA', 'LA', 'P'):
        rgba = imagen.convert('RGBA')
        fondo = Image.new('RGB', rgba.size, (255, 255, 255))
        fondo.paste(rgba, mask=rgba.split()[-1])
        imagen = fondo
    else:
        imagen = imagen.convert('RGB')
    imagen.thumbnail((MAX_LADO, MAX_LADO))
    salida = io.BytesIO()
    imagen.save(salida, 'JPEG', quality=82, optimize=True)
    return salida.getvalue()


def guardar(producto, datos):
    from .models import FotoProducto, Producto
    FotoProducto.objects.update_or_create(producto=producto, defaults={'imagen': datos})
    version = int(time.time())
    Producto.objects.filter(pk=producto.pk).update(foto_version=version)
    producto.foto_version = version


def quitar(producto):
    from .models import FotoProducto, Producto
    FotoProducto.objects.filter(producto=producto).delete()
    Producto.objects.filter(pk=producto.pk).update(foto_version=0)
    producto.foto_version = 0
