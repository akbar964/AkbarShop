from .utils import get_cart


def cart_context(request):
    return {'cart': get_cart(request)}
