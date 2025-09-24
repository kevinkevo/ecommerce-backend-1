import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Cart, CartItem
from .serializers import CartSerializer
from products.models import Product
from products.serializers import ApiResponseSerializer

logger = logging.getLogger(__name__)

class AddToCartView(APIView):
    def post(self, request):
        product_id = request.data.get('productId')
        quantity = int(request.data.get('quantity', 1))
        selected_warranty = request.data.get('selectedWarranty')

        try:
            product = Product.objects.get(id=product_id, in_stock=True)
            if product.stock < quantity:
                return Response(
                    ApiResponseSerializer({
                        'success': False,
                        'data': {},
                        'message': 'Insufficient stock',
                        'errors': [{'message': f'Only {product.stock} items available'}]
                    }).data,
                    status=status.HTTP_400_BAD_REQUEST
                )
            if selected_warranty and selected_warranty != product.warranty:
                return Response(
                    ApiResponseSerializer({
                        'success': False,
                        'data': {},
                        'message': 'Invalid warranty selected',
                        'errors': [{'message': f'Warranty must be {product.warranty}'}]
                    }).data,
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Product.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Product not found',
                    'errors': [{'message': 'Invalid product ID'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )

        if request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=request.user, session_key=None)
            logger.info(f"Authenticated cart for user {request.user.id}: cart_id={cart.id}")
        else:
            if not request.session.session_key:
                request.session.create()
            cart, created = Cart.objects.get_or_create(
                session_key=request.session.session_key,
                user=None
            )
            logger.info(f"Guest cart created/fetched: session_key={request.session.session_key}, cart_id={cart.id}")

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity, 'selected_warranty': selected_warranty}
        )
        if not created:
            cart_item.quantity += quantity
            if selected_warranty:
                cart_item.selected_warranty = selected_warranty
            cart_item.save()

        return Response(
            ApiResponseSerializer({
                'success': True,
                'data': CartSerializer(cart).data,
                'message': 'Item added to cart'
            }).data,
            status=status.HTTP_200_OK
        )

class GetCartView(APIView):
    def get(self, request):
        if request.user.is_authenticated:
            try:
                cart = Cart.objects.get(user=request.user, session_key=None)
                logger.info(f"Authenticated cart fetched for user {request.user.id}: cart_id={cart.id}")
            except Cart.DoesNotExist:
                cart = Cart.objects.create(user=request.user)
                logger.info(f"New authenticated cart created for user {request.user.id}: cart_id={cart.id}")
        else:
            if not request.session.session_key:
                request.session.create()
            try:
                cart = Cart.objects.get(session_key=request.session.session_key, user=None)
                logger.info(f"Guest cart fetched: session_key={request.session.session_key}, cart_id={cart.id}")
            except Cart.DoesNotExist:
                cart = Cart.objects.create(session_key=request.session.session_key)
                logger.info(f"New guest cart created: session_key={request.session.session_key}, cart_id={cart.id}")

        return Response(
            ApiResponseSerializer({
                'success': True,
                'data': CartSerializer(cart).data,
                'message': 'Cart retrieved'
            }).data,
            status=status.HTTP_200_OK
        )

# Other views (UpdateCartItemView, RemoveFromCartView, ClearCartView, ApplyCouponView, MergeCartView) remain unchanged

class UpdateCartItemView(APIView):
    def put(self, request, itemId):
        try:
            cart_item = CartItem.objects.get(id=itemId)
            quantity = int(request.data.get('quantity'))
            selected_warranty = request.data.get('selectedWarranty')

            if cart_item.product.stock < quantity:
                return Response(
                    ApiResponseSerializer({
                        'success': False,
                        'data': {},
                        'message': 'Insufficient stock',
                        'errors': [{'message': f'Only {cart_item.product.stock} items available'}]
                    }).data,
                    status=status.HTTP_400_BAD_REQUEST
                )
            if selected_warranty and selected_warranty != cart_item.product.warranty:
                return Response(
                    ApiResponseSerializer({
                        'success': False,
                        'data': {},
                        'message': 'Invalid warranty selected',
                        'errors': [{'message': f'Warranty must be {cart_item.product.warranty}'}]
                    }).data,
                    status=status.HTTP_400_BAD_REQUEST
                )

            cart_item.quantity = quantity
            cart_item.selected_warranty = selected_warranty or cart_item.selected_warranty
            cart_item.save()

            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': CartSerializer(cart_item.cart).data,
                    'message': 'Cart item updated'
                }).data,
                status=status.HTTP_200_OK
            )
        except CartItem.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Cart item not found',
                    'errors': [{'message': 'Invalid item ID'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )

class RemoveFromCartView(APIView):
    def delete(self, request, itemId):
        try:
            cart_item = CartItem.objects.get(id=itemId)
            cart = cart_item.cart
            cart_item.delete()
            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': CartSerializer(cart).data,
                    'message': 'Item removed from cart'
                }).data,
                status=status.HTTP_200_OK
            )
        except CartItem.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Cart item not found',
                    'errors': [{'message': 'Invalid item ID'}]
                }).data,
                status=status.HTTP_404_NOT_FOUND
            )

class ClearCartView(APIView):
    def post(self, request):
        if request.user.is_authenticated:
            try:
                cart = Cart.objects.get(user=request.user, session_key=None)
                cart.items.all().delete()
                return Response(
                    ApiResponseSerializer({
                        'success': True,
                        'data': CartSerializer(cart).data,
                        'message': 'Cart cleared'
                    }).data,
                    status=status.HTTP_200_OK
                )
            except Cart.DoesNotExist:
                return Response(
                    ApiResponseSerializer({
                        'success': True,
                        'data': {},
                        'message': 'No cart to clear'
                    }).data,
                    status=status.HTTP_200_OK
                )
        else:
            if not request.session.session_key:
                return Response(
                    ApiResponseSerializer({
                        'success': True,
                        'data': {},
                        'message': 'No cart to clear'
                    }).data,
                    status=status.HTTP_200_OK
                )
            try:
                cart = Cart.objects.get(session_key=request.session.session_key, user=None)
                cart.items.all().delete()
                return Response(
                    ApiResponseSerializer({
                        'success': True,
                        'data': CartSerializer(cart).data,
                        'message': 'Cart cleared'
                    }).data,
                    status=status.HTTP_200_OK
                )
            except Cart.DoesNotExist:
                return Response(
                    ApiResponseSerializer({
                        'success': True,
                        'data': {},
                        'message': 'No cart to clear'
                    }).data,
                    status=status.HTTP_200_OK
                )

class ApplyCouponView(APIView):
    def post(self, request):
        coupon_code = request.data.get('code')
        if not coupon_code:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Coupon code required',
                    'errors': [{'message': 'No coupon code provided'}]
                }).data,
                status=status.HTTP_400_BAD_REQUEST
            )

        # Placeholder: Add Coupon model/validation later
        if request.user.is_authenticated:
            try:
                cart = Cart.objects.get(user=request.user, session_key=None)
            except Cart.DoesNotExist:
                cart = Cart.objects.create(user=request.user)
        else:
            if not request.session.session_key:
                request.session.create()
            try:
                cart = Cart.objects.get(session_key=request.session.session_key, user=None)
            except Cart.DoesNotExist:
                cart = Cart.objects.create(session_key=request.session.session_key)

        # Example coupon validation (replace with real logic)
        if coupon_code in ['SAVE10', 'DISCOUNT20']:  # Placeholder
            cart.coupon_code = coupon_code
            cart.save()
            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': CartSerializer(cart).data,
                    'message': 'Coupon applied'
                }).data,
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'Invalid coupon code',
                    'errors': [{'message': 'Coupon code not recognized'}]
                }).data,
                status=status.HTTP_400_BAD_REQUEST
            )

class MergeCartView(APIView):
    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                ApiResponseSerializer({
                    'success': False,
                    'data': {},
                    'message': 'User not authenticated',
                    'errors': [{'message': 'Login required'}]
                }).data,
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not request.session.session_key:
            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': {},
                    'message': 'No guest cart to merge'
                }).data,
                status=status.HTTP_200_OK
            )

        try:
            guest_cart = Cart.objects.get(session_key=request.session.session_key, user=None)
            user_cart, created = Cart.objects.get_or_create(user=request.user, session_key=None)

            for guest_item in guest_cart.items.all():
                user_item, created = CartItem.objects.get_or_create(
                    cart=user_cart,
                    product=guest_item.product,
                    defaults={'quantity': guest_item.quantity, 'selected_warranty': guest_item.selected_warranty}
                )
                if not created:
                    user_item.quantity += guest_item.quantity
                    if guest_item.selected_warranty:
                        user_item.selected_warranty = guest_item.selected_warranty
                    user_item.save()

            if guest_cart.coupon_code:
                user_cart.coupon_code = guest_cart.coupon_code
                user_cart.save()

            guest_cart.delete()
            request.session['session_key'] = None

            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': CartSerializer(user_cart).data,
                    'message': 'Guest cart merged'
                }).data,
                status=status.HTTP_200_OK
            )
        except Cart.DoesNotExist:
            return Response(
                ApiResponseSerializer({
                    'success': True,
                    'data': {},
                    'message': 'No guest cart to merge'
                }).data,
                status=status.HTTP_200_OK
            )