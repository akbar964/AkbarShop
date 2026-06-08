from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, Avg
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Product, Category, Review, Favorite, Order, OrderItem
from .forms import ReviewForm, OrderForm
from .utils import get_cart, add_to_cart, remove_from_cart, update_cart, clear_cart
from django.contrib import messages


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.filter(parent=None)
    products = Product.objects.filter(available=True)

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass

    sort_by = request.GET.get('sort', '-created')
    valid_sorts = ['price', '-price', 'name', '-name', 'created', '-created', 'stock']
    if sort_by in valid_sorts:
        products = products.order_by(sort_by)
    else:
        products = products.order_by('-created')

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    featured_products = Product.objects.filter(featured=True, available=True)[:6]

    context = {
        'category': category,
        'categories': categories,
        'products': products,
        'featured_products': featured_products,
    }
    return render(request, 'shop/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)

    similar_products = Product.objects.filter(
        category=product.category,
        available=True
    ).exclude(id=product.id)[:4]

    reviews = product.reviews.filter(moderated=True)
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0

    if request.method == 'POST' and request.user.is_authenticated:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Спасибо за отзыв! Он будет опубликован после модерации.')
            return redirect('shop:product_detail', slug=product.slug)
    else:
        form = ReviewForm()

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, product=product).exists()

    context = {
        'product': product,
        'similar_products': similar_products,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'form': form,
        'is_favorite': is_favorite,
    }
    return render(request, 'shop/product_detail.html', context)


def search(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(available=True)

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    context = {
        'products': products,
        'query': query,
    }
    return render(request, 'shop/search.html', context)


@require_POST
def cart_add_ajax(request):
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity', 1))

    try:
        product = Product.objects.get(id=product_id, available=True)
        cart_data = add_to_cart(request, product_id, quantity)
        price = product.get_price()

        return JsonResponse({
            'status': 'success',
            'total_items': cart_data['total_items'],
            'total_price': float(cart_data['total_price']),
            'product_name': product.name,
            'price': float(price),
            'quantity': quantity,
        })
    except Product.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Товар не найден'}, status=404)


@require_POST
def cart_remove_ajax(request):
    product_id = request.POST.get('product_id')
    cart_data = remove_from_cart(request, product_id)

    return JsonResponse({
        'status': 'success',
        'total_items': cart_data['total_items'],
        'total_price': float(cart_data['total_price']),
    })


@require_POST
def cart_update_ajax(request):
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity', 0))
    cart_data = update_cart(request, product_id, quantity)

    item_subtotal = 0
    for item in cart_data['items']:
        if str(item['product'].id) == str(product_id):
            item_subtotal = float(item['subtotal'])
            break

    return JsonResponse({
        'status': 'success',
        'total_items': cart_data['total_items'],
        'total_price': float(cart_data['total_price']),
        'item_subtotal': item_subtotal,
    })


def cart_view(request):
    cart_data = get_cart(request)
    context = {
        'cart': cart_data,
    }
    return render(request, 'shop/cart.html', context)


@login_required
def favorites_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('product')
    context = {
        'favorites': favorites,
    }
    return render(request, 'shop/favorites.html', context)


@login_required
@require_POST
def favorite_toggle(request):
    product_id = request.POST.get('product_id')
    product = get_object_or_404(Product, id=product_id)

    favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)
    if not created:
        favorite.delete()
        is_favorite = False
    else:
        is_favorite = True

    return JsonResponse({
        'status': 'success',
        'is_favorite': is_favorite,
    })


@login_required
def checkout(request):
    cart_data = get_cart(request)

    if not cart_data['items']:
        return redirect('shop:product_list')

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = cart_data['total_price']
            order.save()

            for item in cart_data['items']:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity']
                )
                product = item['product']
                product.stock = max(0, product.stock - item['quantity'])
                product.save()

            clear_cart(request)
            messages.success(request, f'Заказ №{order.id} успешно создан!')
            return redirect('shop:order_success', order_id=order.id)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }
        form = OrderForm(initial=initial)

    context = {
        'cart': cart_data,
        'form': form,
    }
    return render(request, 'shop/checkout.html', context)


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/order_success.html', {'order': order})
