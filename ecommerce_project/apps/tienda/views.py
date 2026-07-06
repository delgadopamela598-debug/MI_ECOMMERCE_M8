from django.shortcuts import render

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Producto, Orden, ItemOrden
from .forms import ProductoForm

# --- VISTAS PÚBLICAS Y CLIENTE ---

def catalogo(request):
    productos = Producto.objects.filter(stock__gt=0)
    return render(request, 'tienda/catalogo.html', {'productos': productos})

def ver_carrito(request):
    carrito = request.session.get('carrito', {})
    total = 0
    productos_en_carrito = []
    
    for producto_id, cantidad in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)
        subtotal = producto.precio * cantidad
        total += subtotal
        productos_en_carrito.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal
        })
        
    return render(request, 'tienda/carrito.html', {'carrito': productos_en_carrito, 'total': total})

def agregar_al_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    carrito[str(producto_id)] = carrito.get(str(producto_id), 0) + 1
    request.session['carrito'] = carrito
    messages.success(request, "Producto añadido al carrito.")
    return redirect('catalogo')

@login_required
def confirmar_compra(request):
    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, "Tu carrito está vacío.")
        return redirect('catalogo')
        
    # Crear la Orden en BD
    orden = Orden.objects.create(usuario=request.user, total=0)
    total = 0
    
    for producto_id, cantidad in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)
        subtotal = producto.precio * cantidad
        total += subtotal
        
        # Guardar ítem y restar stock
        ItemOrden.objects.create(producto=producto, orden=orden, cantidad=cantidad, subtotal=subtotal)
        producto.stock -= cantidad
        producto.save()
        
    orden.total = total
    orden.completada = True
    orden.save()
    
    # Limpiar carrito
    request.session['carrito'] = {}
    messages.success(request, f"¡Compra confirmada! Orden N° {orden.id} registrada con éxito.")
    return redirect('catalogo')

# --- VISTAS DE ADMINISTRACIÓN (Solo Staff/Admin) ---

@user_passes_test(lambda u: u.is_staff)
def admin_productos(request):
    productos = Producto.objects.all()
    form = ProductoForm()
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto creado correctamente.")
            return redirect('admin_productos')
    return render(request, 'tienda/admin_productos.html', {'productos': productos, 'form': form})
def detalle_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    return render(request, 'tienda/detalle.html', {'producto': producto})