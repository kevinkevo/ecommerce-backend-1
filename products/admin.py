from django.contrib import admin
from .models import Product, Category, HeroBanner

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'product_count', 'featured']
    list_filter = ['featured']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    fields = ['name', 'slug', 'description', 'image', 'featured']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'price', 'category', 'brand', 'condition', 'stock', 'in_stock', 'featured', 'on_sale']
    list_filter = ['category', 'brand', 'condition', 'in_stock', 'featured', 'on_sale']
    search_fields = ['name', 'description', 'brand', 'tags', 'features']
    prepopulated_fields = {'slug': ('name',)}
    fields = [
        'name', 'slug', 'description', 'price', 'original_price', 'discount',
        'category', 'brand', 'condition', 'warranty', 'stock', 'images',
        'rating', 'review_count', 'tags', 'features', 'in_stock',
        'featured', 'best_seller', 'on_sale', 'seo_title', 'seo_description'
    ]
    readonly_fields = ['created_at', 'updated_at']



@admin.register(HeroBanner)
class HeroBannerAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "subtitle", "created_at")
    search_fields = ("title", "subtitle")
    list_filter = ("created_at",)
    ordering = ("-created_at",)



