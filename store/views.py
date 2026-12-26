from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Product, ProductSize, ProductImage, PaymentMethod, Cart, CartItem, Order, OrderItem, HeroBanner
from django.http import JsonResponse

def landing_view(request):
    banner = HeroBanner.objects.filter(is_active=True).last()
    return render(request, 'store/landing.html', {'banner': banner})

def home_view(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'store/home.html', {'products': products})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'store/product_detail.html', {'product': product})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True})
            return redirect('home')
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Invalid username or password'})
            messages.error(request, 'Invalid username or password')
    return render(request, 'store/login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if User.objects.filter(username=username).exists():
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Username already exists'})
            messages.error(request, 'Username already exists')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            auth_login(request, user)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True})
            messages.success(request, 'Registration successful')
            return redirect('home')
    return render(request, 'store/register.html')

def logout_view(request):
    auth_logout(request)
    return redirect('home')

@login_required
def add_to_cart(request, product_id):
    if request.method != 'POST':
        return redirect('product_detail', product_id=product_id)
        
    product = get_object_or_404(Product, id=product_id)
    try:
        qty = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        qty = 1
    size_name = request.POST.get('size', 'M')
    
    # Get the specific size stock
    product_size = ProductSize.objects.filter(product=product, size=size_name).first()
    
    if not product_size or product_size.stock <= 0:
        messages.error(request, f"Stok size {size_name} habis.")
        return redirect('product_detail', product_id=product.id)
        
    cart, created = Cart.objects.get_or_create(user=request.user)
    item, item_created = CartItem.objects.get_or_create(cart=cart, product=product, size=size_name)
    
    if not item_created:
        if item.quantity + qty > product_size.stock:
            messages.error(request, f"Hanya tersedia {product_size.stock} stok untuk size {size_name}.")
        else:
            item.quantity += qty
            messages.success(request, f"Jumlah {product.name} (Size {size_name}) diperbarui di keranjang.")
    else:
        if qty > product_size.stock:
            item.quantity = product_size.stock
            messages.warning(request, f"Stok terbatas, hanya {product_size.stock} ditambahkan.")
        else:
            item.quantity = qty
        messages.success(request, f"{product.name} (Size {size_name}) ditambahkan ke keranjang.")
    
    item.save()
    
    if request.POST.get('action') == 'buy':
        return redirect('checkout')
        
    return redirect('cart')

@login_required
def update_cart_quantity(request, item_id, action):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_size = ProductSize.objects.filter(product=item.product, size=item.size).first()
    
    stock_available = product_size.stock if product_size else 0

    if action == 'increase':
        if item.quantity + 1 <= stock_available:
            item.quantity += 1
            item.save()
        else:
            messages.error(request, "Melebihi stok tersedia.")
    elif action == 'decrease':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
        else:
            item.delete()
    elif action == 'remove':
        item.delete()
        
    return redirect('cart')

@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    total = sum(i.total_price() for i in cart.items.all())
    return render(request, 'store/cart.html', {'cart': cart, 'total': total})

@login_required
def checkout_view(request):
    cart = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.items.exists():
        return redirect('cart')
        
    payment_methods = PaymentMethod.objects.filter(is_active=True)
    subtotal = sum(i.total_price() for i in cart.items.all())
    
    if request.method == 'POST':
        address = request.POST.get('address')
        pm_id = request.POST.get('payment_method')
        distance = request.POST.get('distance', 0)
        
        try:
            distance = float(distance)
        except ValueError:
            distance = 0
            
        if not address or not pm_id:
            messages.error(request, "Lengkapi alamat dan metode pembayaran.")
            return redirect('checkout')
            
        pm = get_object_or_404(PaymentMethod, id=pm_id)
        
        # Shipping cost: 3000 per km
        shipping_cost = int(float(distance) * 3000)
        total_amount = subtotal + shipping_cost
        
        order = Order.objects.create(
            user=request.user,
            payment_method=pm,
            address=address,
            distance=distance,
            shipping_cost=shipping_cost,
            total_amount=total_amount,
            status='pending'
        )
        
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
                size=item.size
            )
            
        # Empty the cart
        cart.items.all().delete()
        messages.success(request, "Pesanan berhasil dibuat!")
        return redirect('order_detail', order_id=order.id)
        
    return render(request, 'store/checkout.html', {'cart': cart, 'subtotal': subtotal, 'payment_methods': payment_methods})

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_list.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    if request.user.is_staff:
        order = get_object_or_404(Order, id=order_id)
    else:
        order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if request.method == 'POST':
        receipt = request.FILES.get('payment_receipt')
        if receipt:
            order.payment_receipt = receipt
            order.status = 'paid' # Automatically change status to 'paid' when receipt uploaded
            order.save()
            messages.success(request, "Bukti pembayaran berhasil diupload.")
            return redirect('order_detail', order_id=order.id)
            
    return render(request, 'store/order_detail.html', {'order': order})

# Admin Views
@login_required
def dashboard(request):
    if not request.user.is_staff:
        return redirect('home')
    orders = Order.objects.all().order_by('-created_at')
    products = Product.objects.all()
    banners = HeroBanner.objects.all().order_by('-created_at')
    return render(request, 'store/admin_dashboard.html', {
        'orders': orders, 
        'products': products,
        'banners': banners
    })

@login_required
def add_banner(request):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        title = request.POST.get('title')
        subtitle = request.POST.get('subtitle')
        image = request.FILES.get('image')
        is_active = request.POST.get('is_active') == 'on'
        
        if is_active:
            HeroBanner.objects.all().update(is_active=False)
            
        HeroBanner.objects.create(
            title=title,
            subtitle=subtitle,
            image=image,
            is_active=is_active
        )
        messages.success(request, "Banner created successfully.")
        return redirect('dashboard')
    return render(request, 'store/add_banner.html')

@login_required
def edit_banner(request, banner_id):
    if not request.user.is_staff:
        return redirect('home')
    banner = get_object_or_404(HeroBanner, id=banner_id)
    if request.method == 'POST':
        banner.title = request.POST.get('title')
        banner.subtitle = request.POST.get('subtitle')
        if request.FILES.get('image'):
            banner.image = request.FILES.get('image')
        is_active = request.POST.get('is_active') == 'on'
        
        if is_active and not banner.is_active:
            HeroBanner.objects.all().update(is_active=False)
        
        banner.is_active = is_active
        banner.save()
        messages.success(request, "Banner updated successfully.")
        return redirect('dashboard')
    return render(request, 'store/edit_banner.html', {'banner': banner})

@login_required
def delete_banner(request, banner_id):
    if not request.user.is_staff:
        return redirect('home')
    banner = get_object_or_404(HeroBanner, id=banner_id)
    banner.delete()
    messages.success(request, "Banner deleted.")
    return redirect('dashboard')

@login_required
def approve_order(request, order_id):
    if not request.user.is_staff:
        return redirect('home')
        
    order = get_object_or_404(Order, id=order_id)
    if order.status != 'approved':
        # Decrease stock for each size
        for item in order.items.all():
            product_size = ProductSize.objects.filter(product=item.product, size=item.size).first()
            if product_size and product_size.stock >= item.quantity:
                product_size.stock -= item.quantity
                product_size.save()
            else:
                messages.error(request, f"Stok {item.product.name} (Size {item.size}) tidak cukup.")
                return redirect('dashboard')
                
        order.status = 'approved'
        order.save()
        messages.success(request, f"Order #{order.id} approved and stock decreased.")
    return redirect('dashboard')

@login_required
def reject_order(request, order_id):
    if not request.user.is_staff:
        return redirect('home')
        
    order = get_object_or_404(Order, id=order_id)
    if order.status == 'pending' or order.status == 'paid':
        order.status = 'rejected'
        order.save()
        messages.success(request, f"Order #{order.id} rejected.")
    return redirect('dashboard')

@login_required
def delete_order(request, order_id):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        order_id_num = order.id
        order.delete()
        messages.success(request, f"Order #{order_id_num} deleted.")
    return redirect('dashboard')

@login_required
def add_product(request):
    if not request.user.is_staff:
        return redirect('home')
        
    if request.method == 'POST':
        name = request.POST.get('name')
        desc = request.POST.get('description')
        price = request.POST.get('price')
        image = request.FILES.get('image')
        
        additional_images = request.FILES.getlist('additional_images')
        
        sizes = request.POST.getlist('sizes[]')
        stocks = request.POST.getlist('stocks[]')
        
        product = Product.objects.create(name=name, description=desc, price=price, image=image)
        
        for img in additional_images:
            ProductImage.objects.create(product=product, image=img)
            
        for size, stock in zip(sizes, stocks):
            if size and stock:
                ProductSize.objects.create(product=product, size=size, stock=stock)
                
        messages.success(request, f"Produk {name} berhasil ditambahkan dengan {len(sizes)} varian size.")
        return redirect('dashboard')
    return render(request, 'store/add_product.html')

@login_required
def edit_product(request, product_id):
    if not request.user.is_staff:
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.description = request.POST.get('description')
        product.price = request.POST.get('price')
        
        if request.FILES.get('image'):
            product.image = request.FILES.get('image')
            
        product.save()

        # Handle Additional Images
        new_additional_images = request.FILES.getlist('additional_images')
        for img in new_additional_images:
            ProductImage.objects.create(product=product, image=img)
        
        # Handle Deletion of Additional Images
        delete_images = request.POST.getlist('delete_images[]')
        if delete_images:
            ProductImage.objects.filter(id__in=delete_images, product=product).delete()

        # Update Sizes
        sizes = request.POST.getlist('sizes[]')
        stocks = request.POST.getlist('stocks[]')
        
        # Simple approach: clear and recreation (or filter and update)
        product.sizes.all().delete()
        for size, stock in zip(sizes, stocks):
            if size and stock:
                ProductSize.objects.create(product=product, size=size, stock=stock)

        messages.success(request, "Product updated successfully.")
        return redirect('dashboard')
        
    return render(request, 'store/edit_product.html', {'product': product})

@login_required
def delete_product(request, product_id):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        product_name = product.name
        product.delete()
        messages.success(request, f"Product {product_name} deleted.")
    return redirect('dashboard')
