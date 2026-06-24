from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import Category, Product, Supplier, Purchase, Sale

# ====================== HOME / DASHBOARD ======================
def home(request):
    total_products = Product.objects.count()
    low_stock = Product.objects.filter(quantity__lte=10).count()
    total_sales_today = Sale.objects.filter(sale_date__date=timezone.now().date()).count()
    
    context = {
        'total_products': total_products,
        'low_stock': low_stock,
        'total_sales_today': total_sales_today,
    }

    return render(request, 'home.html', context)

# ====================== PRODUCT CRUD =====================
@login_required
def product_list(request):
    products = Product.objects.all().order_by('-date_added')
    return render(request, 'product_list.html', {'products': products})

@login_required
def product_add(request):
    categories = Category.objects.all()
    
    if request.method == 'POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        reorder_level = request.POST.get('reorder_level', 10)
        
        if name and category_id and price and quantity:
            Product.objects.create(
                name=name,
                category_id=category_id,
                price=price,
                quantity=quantity,
                reorder_level=reorder_level
            )
            return redirect('product_list')
            
    
    
    return render(request, 'product_add.html', {'categories': categories})

@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    
    if request.method == 'POST':
        product.name = request.POST['name']
        product.category_id = request.POST['category']
        product.price = request.POST['price']
        product.quantity = request.POST['quantity']
        product.reorder_level = request.POST.get('reorder_level', 10)
        product.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('product_list')
    
    return render(request, 'product_edit.html', {'product': product, 'categories': categories})

@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, 'Product deleted successfully!')
    return redirect('product_list')

# ====================== OTHER VIEWS (utazihitaji baadaye) ======================
@login_required
def sale_product(request):
    products = Product.objects.all()
    if request.method == 'POST':
        product_id = request.POST['product']
        quantity = int(request.POST['quantity'])
        product = get_object_or_404(Product, pk=product_id)
        
        if product.quantity >= quantity:
            total_price = product.price * quantity
            Sale.objects.create(product=product, quantity=quantity, total_price=total_price)
            product.quantity -= quantity
            product.save()
            messages.success(request, f'Sold {quantity} {product.name} successfully!')
            return redirect('product_list')
        else:
            messages.error(request, 'Not enough stock!')
    
    return render(request, 'sale_product.html', {'products': products})

def about(request):
    return render(request, 'about.html')

# Context processor for base template (optional)
def base_context(request):
    return {
        'low_stock_alert': Product.objects.filter(quantity__lte=10).count()
    }
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm

# ====================== AUTHENTICATION ======================
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('login')