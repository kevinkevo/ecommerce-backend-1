from django.urls import path
from .views import (
    AddToCartView,
    GetCartView,
    UpdateCartItemView,
    RemoveFromCartView,
    ClearCartView,
    ApplyCouponView,
    MergeCartView,
)

urlpatterns = [
    path('', GetCartView.as_view(), name='get-cart'),
    path('add/', AddToCartView.as_view(), name='add-to-cart'),
    path('items/<str:itemId>/update/', UpdateCartItemView.as_view(), name='update-cart-item'),
    path('items/<str:itemId>/remove/', RemoveFromCartView.as_view(), name='remove-from-cart'),
    path('clear/', ClearCartView.as_view(), name='clear-cart'),
    path('apply-coupon/', ApplyCouponView.as_view(), name='apply-coupon'),
    path('merge/', MergeCartView.as_view(), name='merge-cart'),
]
