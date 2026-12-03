from django.urls import path
from . import views

urlpatterns = [
    # Inicio
    path('', views.inicio, name='inicio'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Menú y pedido
    path('menu/', views.menu, name='menu'),
    path('menu/agregar/<int:pk>/', views.agregar_pedido, name='agregar_pedido'),

    # Pago
    path('pago/', views.pago, name='pago'),
    path('pago/cobrar/', views.cobrar, name='cobrar'),
    path('pago/quitar/<int:pk>/', views.quitar_item, name='quitar_item'),
    path('pago/vaciar/', views.vaciar_pedido, name='vaciar_pedido'),

    # Registro de pagos
    path('pagos/', views.lista_pagos, name='lista_pagos'),
    path('pagos/excel/', views.exportar_pagos_excel, name='exportar_pagos_excel'),
    path('pagos/pdf/', views.exportar_pagos_pdf, name='exportar_pagos_pdf'),
    path('pagos/aprobar/<int:pk>/', views.aprobar_pago, name='aprobar_pago'),
    path('pagos/eliminar/<int:pk>/', views.eliminar_pago, name='eliminar_pago'),

    # Categorias
    path('categorias/', views.lista_categorias, name='lista_categorias'),
    path('categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('categorias/editar/<int:pk>/', views.editar_categoria, name='editar_categoria'),
    path('categorias/eliminar/<int:pk>/', views.eliminar_categoria, name='eliminar_categoria'),

    # Productos y recetas
    path('productos/', views.lista_productos, name='lista_productos'),
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path('productos/editar/<int:pk>/', views.editar_producto, name='editar_producto'),
    path('productos/eliminar/<int:pk>/', views.eliminar_producto, name='eliminar_producto'),
    path('productos/<int:pk>/foto/', views.foto_producto, name='foto_producto'),
    path('productos/<int:pk>/receta/', views.receta_producto, name='receta_producto'),
    path('receta/quitar/<int:pk>/', views.quitar_receta, name='quitar_receta'),

    # Clientes
    path('clientes/', views.lista_clientes, name='lista_clientes'),
    path('clientes/crear/', views.crear_cliente, name='crear_cliente'),
    path('clientes/editar/<int:pk>/', views.editar_cliente, name='editar_cliente'),
    path('clientes/eliminar/<int:pk>/', views.eliminar_cliente, name='eliminar_cliente'),

    # Empleados
    path('empleados/', views.lista_empleados, name='lista_empleados'),
    path('empleados/crear/', views.crear_empleado, name='crear_empleado'),
    path('empleados/editar/<int:pk>/', views.editar_empleado, name='editar_empleado'),
    path('empleados/eliminar/<int:pk>/', views.eliminar_empleado, name='eliminar_empleado'),

    # Mesas
    path('mesas/', views.lista_mesas, name='lista_mesas'),
    path('mesas/agregar/', views.agregar_mesa, name='agregar_mesa'),
    path('mesas/ocupar/<int:pk>/', views.ocupar_mesa, name='ocupar_mesa'),
    path('mesas/liberar/<int:pk>/', views.liberar_mesa, name='liberar_mesa'),
    path('mesas/eliminar/<int:pk>/', views.eliminar_mesa, name='eliminar_mesa'),

    # Stock de ingredientes
    path('stock/', views.lista_ingredientes, name='lista_ingredientes'),
    path('stock/crear/', views.crear_ingrediente, name='crear_ingrediente'),
    path('stock/editar/<int:pk>/', views.editar_ingrediente, name='editar_ingrediente'),
    path('stock/eliminar/<int:pk>/', views.eliminar_ingrediente, name='eliminar_ingrediente'),
    path('stock/reabastecer/<int:pk>/', views.reabastecer, name='reabastecer'),
]
