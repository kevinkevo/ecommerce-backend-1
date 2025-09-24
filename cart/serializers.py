from rest_framework import serializers
from .models import Cart, CartItem
from products.serializers import ProductMiniSerializer, ApiResponseSerializer

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductMiniSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()
    addedAt = serializers.DateTimeField(source='created_at', format='%Y-%m-%dT%H:%M:%S.%fZ')
    selectedWarranty = serializers.CharField(source='selected_warranty', allow_null=True, required=False)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'quantity', 'selectedWarranty', 'subtotal', 'addedAt']

    def get_subtotal(self, obj):
        price = obj.product.price
        if obj.product.discount:
            price = price * (1 - obj.product.discount / 100)
        return float(obj.quantity * price)



class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()
    subtotal = serializers.SerializerMethodField()
    tax = serializers.SerializerMethodField()
    shipping = serializers.SerializerMethodField()
    discount = serializers.SerializerMethodField()
    itemCount = serializers.SerializerMethodField()
    userId = serializers.CharField(source='user.id', read_only=True, allow_null=True)
    couponCode = serializers.CharField(source='coupon_code', allow_null=True)
    updatedAt = serializers.DateTimeField(source='updated_at', format='%Y-%m-%dT%H:%M:%S.%fZ')
    id = serializers.CharField()

    class Meta:
        model = Cart
        fields = [
            'id', 'userId', 'items', 'total', 'subtotal', 'tax', 'shipping',
            'discount', 'couponCode', 'itemCount', 'updatedAt'
        ]

    def get_subtotal(self, obj):
        return float(sum(
            item.quantity * (item.product.price * (1 - item.product.discount / 100) if item.product.discount else item.product.price)
            for item in obj.items.all()
        ))

    def get_tax(self, obj):
        return float(self.get_subtotal(obj) * 0.16)  # Kenya VAT 16%

    def get_shipping(self, obj):
        return 500.0  # KES 500

    def get_discount(self, obj):
        if obj.coupon_code:
            return 1000.0  # KES 1000 for coupons
        return 0.0

    def get_total(self, obj):
        subtotal = self.get_subtotal(obj)
        tax = self.get_tax(obj)
        shipping = self.get_shipping(obj)
        discount = self.get_discount(obj)
        return float(subtotal + tax + shipping - discount)

    def get_itemCount(self, obj):
        return sum(item.quantity for item in obj.items.all())