from rest_framework import serializers
from .models import Product, Category

class ApiErrorSerializer(serializers.Serializer):
    field = serializers.CharField(required=False)
    message = serializers.CharField()
    code = serializers.CharField(required=False)

class ResponseMetaSerializer(serializers.Serializer):
    page = serializers.IntegerField(required=False)
    limit = serializers.IntegerField(required=False)
    total = serializers.IntegerField(required=False)
    totalPages = serializers.IntegerField(required=False)
    hasNext = serializers.BooleanField(required=False)
    hasPrev = serializers.BooleanField(required=False)

class ApiResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField(default=True)
    data = serializers.JSONField()
    message = serializers.CharField()
    errors = ApiErrorSerializer(many=True, required=False)
    meta = ResponseMetaSerializer(required=False)

class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'product_count', 'featured']

class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price', 'original_price', 'discount',
            'category', 'brand', 'condition', 'warranty', 'stock', 'images', 'rating',
            'review_count', 'tags', 'features', 'in_stock', 'featured', 'best_seller',
            'on_sale', 'seo_title', 'seo_description', 'created_at', 'updated_at'
        ]






from rest_framework import serializers
from .models import HeroBanner

class HeroBannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroBanner
        fields = ['id', 'title', 'subtitle', 'images', 'is_active', 'created_at', 'updated_at']



class ProductMiniSerializer(serializers.ModelSerializer):
    price = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "name", "slug", "price", "images", "in_stock"]

    def get_price(self, obj):
        return float(obj.price)


