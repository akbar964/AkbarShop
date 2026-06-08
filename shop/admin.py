from django.contrib import admin
from .models import Category, Product, ProductImage, Review, Favorite, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent']
    prepopulated_fields = {'slug': ('name',)}


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'discount_price', 'stock', 'available', 'featured', 'new']
    list_filter = ['available', 'featured', 'new', 'category']
    list_editable = ['price', 'discount_price', 'stock', 'available', 'featured', 'new']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'moderated', 'created_at']
    list_editable = ['moderated']
    list_filter = ['moderated', 'rating']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'price', 'quantity']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'first_name', 'last_name', 'email', 'status', 'paid', 'total_price', 'created']
    list_filter = ['status', 'paid']
    list_editable = ['status', 'paid']
    inlines = [OrderItemInline]


admin.site.register(Favorite)
