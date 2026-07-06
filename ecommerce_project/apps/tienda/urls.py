from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo, name='catalogo'),
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/confirmar/', views.confirmar_compra, name='confirmar_compra'),
    path('admin-productos/', views.admin_productos, name='admin_productos'),
    # ... (tus otras rutas)
    path('producto/<int:producto_id>/', views.detalle_producto, name='detalle_producto'),
]