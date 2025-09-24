import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from django.db import transaction

from .models import Order, OrderItem, OrderTracking
from .serializers import OrderSerializer, CreateOrderSerializer, OrderTrackingSerializer
from products.serializers import ApiResponseSerializer
from cart.models import Cart

User = get_user_model()
logger = logging.getLogger(__name__)


User = get_user_model()
logger = logging.getLogger(__name__)


def format_serializer_errors(errors):
    """Convert DRF validation errors to a list of dicts with 'message' key."""
    formatted = []
    for field, msgs in errors.items():
        if isinstance(msgs, list):
            for msg in msgs:
                formatted.append({'field': field, 'message': str(msg)})
        else:
            formatted.append({'field': field, 'message': str(msgs)})
    return formatted


class CreateOrderView(APIView):
    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            logger.error(f"Invalid order data: {serializer.errors}")
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Invalid data',
                    'errors': format_serializer_errors(serializer.errors)
                }).data,
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data
        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key if not user else None
        if not session_key:
            request.session.create()
            session_key = request.session.session_key

        try:
            cart = Cart.objects.get(user=user, session_key=session_key)
            if not cart.items.exists():
                return Response(
                    ApiResponseSerializer({
                        'success': False,
                        'data': {},
                        'message': 'Cart is empty',
                        'errors': [{'message': 'Cart has no items'}]
                    }).data,
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Cart.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Cart not found',
                    'errors': [{'message': 'Cart does not exist for this session/user'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )

        with transaction.atomic():
            cart_totals = cart.get_totals() if hasattr(cart, "get_totals") else {
                "subtotal": 0, "tax": 0, "shipping": 500, "discount": 0, "total": 0
            }

            payment_method = data['paymentMethod'] if isinstance(data['paymentMethod'], str) else data['paymentMethod'].get('type', 'cash_on_delivery')

            order = Order.objects.create(
                user=user,
                session_key=session_key,
                shipping_address=data['shippingAddress'],
                payment_method=payment_method,
                payment_status='pending',
                subtotal=cart_totals["subtotal"],
                tax=cart_totals["tax"],
                shipping=cart_totals["shipping"],
                discount=cart_totals["discount"],
                total=cart_totals["total"],
                coupon_code=getattr(cart, "coupon_code", None),
            )

            for item in cart.items.all():
                price = item.product.price
                if getattr(item.product, "discount", 0):
                    price = price * (1 - item.product.discount / 100)

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=price,
                    subtotal=item.quantity * price,
                )

            cart.items.all().delete()

            OrderTracking.objects.create(
                order=order,
                status='pending',
                message='Order created'
            )

        logger.info(f"Order created: order_id={order.id}, user_id={user.id if user else 'guest'}")

        # ✅ Send response matching Order TypeScript interface
        return Response(
            ApiResponseSerializer({
                'success': True,
                'data': OrderSerializer(order).data,
                'message': 'Order created successfully'
            }).data,
            status=status.HTTP_201_CREATED
        )



class GetOrdersView(APIView):
    def get(self, request):
        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key if not user else None
        if not session_key and not user:
            request.session.create()
            session_key = request.session.session_key

        page = int(request.query_params.get('page', 1))
        limit = int(request.query_params.get('limit', 10))
        offset = (page - 1) * limit

        if user:
            orders = Order.objects.filter(user=user).order_by('-created_at')[offset:offset + limit]
        else:
            orders = Order.objects.filter(session_key=session_key).order_by('-created_at')[offset:offset + limit]

        return Response(
            ApiResponseSerializer({
                'success': True,
                'data': OrderSerializer(orders, many=True).data,
                'message': 'Orders retrieved successfully'
            }).data,
            status=status.HTTP_200_OK
        )


class GetOrderView(APIView):
    def get(self, request, order_id):
        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key if not user else None

        try:
            order = Order.objects.get(id=order_id)
            if user and order.user != user:
                raise Order.DoesNotExist
            if not user and order.session_key != session_key:
                raise Order.DoesNotExist

            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': OrderSerializer(order).data,
                    'message': 'Order retrieved successfully'
                }).data,
                status=status.HTTP_200_OK
            )
        except Order.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Order not found',
                    'errors': [{'message': 'Order not found or you do not have permission'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )


class TrackOrderView(APIView):
    def get(self, request, order_id):
        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key if not user else None

        try:
            order = Order.objects.get(id=order_id)
            if user and order.user != user:
                raise Order.DoesNotExist
            if not user and order.session_key != session_key:
                raise Order.DoesNotExist

            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': {'tracking': OrderTrackingSerializer(order.tracking.all(), many=True).data},
                    'message': 'Tracking information retrieved'
                }).data,
                status=status.HTTP_200_OK
            )
        except Order.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Order not found',
                    'errors': [{'message': 'Order not found or you do not have permission'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )


class CancelOrderView(APIView):
    def post(self, request, order_id):
        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key if not user else None

        try:
            order = Order.objects.get(id=order_id)
            if user and order.user != user:
                raise Order.DoesNotExist
            if not user and order.session_key != session_key:
                raise Order.DoesNotExist

            if order.status in ['shipped', 'delivered']:
                return Response(
                    ApiResponseSerializer({
                        'success': False,
                        'data': {},
                        'message': 'Cannot cancel order',
                        'errors': [{'message': 'Order already shipped or delivered'}]
                    }).data,
                    status=status.HTTP_400_BAD_REQUEST
                )

            order.status = 'cancelled'
            order.payment_status = 'failed'
            order.save()

            OrderTracking.objects.create(
                order=order,
                status='cancelled',
                message='Order cancelled by user'
            )

            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': OrderSerializer(order).data,
                    'message': 'Order cancelled successfully'
                }).data,
                status=status.HTTP_200_OK
            )
        except Order.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Order not found',
                    'errors': [{'message': 'Order not found or you do not have permission'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )
