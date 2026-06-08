from django import template
from shop.utils import get_cart

register = template.Library()


@register.simple_tag(takes_context=True)
def cart_total_items(context):
    request = context['request']
    cart = get_cart(request)
    return cart['total_items']
