from django.conf import settings
from .models import Product

CART_SESSION_ID = getattr(settings, 'CART_SESSION_ID', 'cart')


def get_cart(request):
    cart = request.session.get(CART_SESSION_ID, {})
    cart_items = []
    total_price = 0
    total_items = 0

    for product_id, item in cart.items():
        try:
            product = Product.objects.get(id=int(product_id))
            quantity = item.get('quantity', 1)
            price = product.get_price()
            subtotal = float(price) * quantity
            total_price += subtotal
            total_items += quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
                'price': price,
            })
        except Product.DoesNotExist:
            continue

    return {
        'items': cart_items,
        'total_price': total_price,
        'total_items': total_items,
    }


def add_to_cart(request, product_id, quantity=1):
    cart = request.session.get(CART_SESSION_ID, {})
    product_id = str(product_id)

    if product_id in cart:
        cart[product_id]['quantity'] += quantity
    else:
        cart[product_id] = {'quantity': quantity}

    request.session[CART_SESSION_ID] = cart
    return get_cart(request)


def remove_from_cart(request, product_id):
    cart = request.session.get(CART_SESSION_ID, {})
    product_id = str(product_id)
    if product_id in cart:
        del cart[product_id]
    request.session[CART_SESSION_ID] = cart
    return get_cart(request)


def update_cart(request, product_id, quantity):
    cart = request.session.get(CART_SESSION_ID, {})
    product_id = str(product_id)
    if quantity > 0:
        cart[product_id] = {'quantity': quantity}
    else:
        if product_id in cart:
            del cart[product_id]
    request.session[CART_SESSION_ID] = cart
    return get_cart(request)


def clear_cart(request):
    request.session[CART_SESSION_ID] = {}
    return get_cart(request)
