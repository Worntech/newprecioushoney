from .forms import ContactForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Product1
from .forms import Product1Form
import urllib.parse


def homemyweb(request):
    return render(request, 'myweb/homemyweb.html')

def about(request):
    """
    Renders the About page for Precious Honey.
    Keep it simple; if later you want dynamic stats (e.g., beekeeper counts, batches),
    pass them via context here.
    """
    return render(request, "myweb/about.html")

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully. We'll get back to you soon!")
            return redirect('myweb:contact')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ContactForm()

    return render(request, "myweb/contact.html", {"form": form})

# List all products
def product_list(request):
    products = Product1.objects.all().order_by('-created_at')
    return render(request, 'myweb/product_list.html', {'products': products})

# View product details
def product_detail(request, pk):
    product = get_object_or_404(Product1, pk=pk)
    whatsapp_message = f"Hello! I want to order the product: {product.name} priced at Tsh {product.price}."
    whatsapp_message_encoded = urllib.parse.quote(whatsapp_message)
    whatsapp_link = f"https://wa.me/255XXXXXXXXX?text={whatsapp_message_encoded}"  # Badilisha namba ya whatsapp
    return render(request, 'myweb/product_detail.html', {'product': product, 'whatsapp_link': whatsapp_link})

# Add new product
def product_create(request):
    form = Product1Form(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Product added successfully!')
        return redirect('myweb:product_list')
    return render(request, 'myweb/product_form.html', {'form': form, 'title': 'Add Product'})

# Edit product
def product_update(request, pk):
    product = get_object_or_404(Product1, pk=pk)
    form = Product1Form(request.POST or None, request.FILES or None, instance=product)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('myweb:product_list')
    return render(request, 'myweb/product_form.html', {'form': form, 'title': 'Edit Product'})

# Delete product
def product_delete(request, pk):
    product = get_object_or_404(Product1, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('myweb:product_list')
    return render(request, 'myweb/product_confirm_delete.html', {'product': product})