from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('category/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('search/', views.search, name='search'),

    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/', views.cart_add_ajax, name='cart_add_ajax'),
    path('cart/remove/', views.cart_remove_ajax, name='cart_remove_ajax'),
    path('cart/update/', views.cart_update_ajax, name='cart_update_ajax'),

    path('favorites/', views.favorites_view, name='favorites'),
    path('favorite/toggle/', views.favorite_toggle, name='favorite_toggle'),

    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
]
