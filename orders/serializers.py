from rest_framework import serializers
from .models import Order, OrderItem, OrderTracking
from products.serializers import ProductSerializer  # Full product serializer
from users.serializers import UserSerializer  # For customer details


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price', 'subtotal']


class OrderTrackingSerializer(serializers.ModelSerializer):
    timestamp = serializers.DateTimeField(format='%Y-%m-%dT%H:%M:%S.%fZ')
    message = serializers.CharField()

    class Meta:
        model = OrderTracking
        fields = ['status', 'message', 'timestamp']


class OrderSerializer(serializers.ModelSerializer):
    # Map backend fields to frontend-friendly camelCase
    userId = serializers.IntegerField(source="user.id", read_only=True)
    userEmail = serializers.EmailField(source="user.email", read_only=True)
    orderNumber = serializers.CharField(source="order_number", read_only=True)
    shippingAddress = serializers.JSONField(source="shipping_address", read_only=True)
    couponCode = serializers.CharField(source="coupon_code", read_only=True)
    paymentMethod = serializers.CharField(source="payment_method", read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    orderTracking = serializers.SerializerMethodField()
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "orderNumber",
            "userId",
            "userEmail",
            "shippingAddress",
            "paymentMethod",
            "payment_status",
            "subtotal",
            "tax",
            "shipping",
            "discount",
            "total",
            "couponCode",
            "status",
            "createdAt",
            "updatedAt",
            "items",
            "orderTracking",
        ]

    def get_orderTracking(self, obj):
        tracking_qs = obj.tracking.all()
        return OrderTrackingSerializer(tracking_qs, many=True).data



class CreateOrderSerializer(serializers.Serializer):
    userId = serializers.CharField(required=False, allow_null=True)
    items = serializers.ListField(
        child=serializers.DictField(),
        required=False  # If missing → we’ll copy from cart
    )
    shippingAddress = serializers.DictField()
    paymentMethod = serializers.CharField()  # FIX: should be a string like 'cash_on_delivery' or 'mpesa'
    couponCode = serializers.CharField(required=False, allow_blank=True, allow_null=True)
