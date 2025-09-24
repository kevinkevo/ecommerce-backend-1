from django.urls import path
from .views import (
    CreateOrderView,
    GetOrdersView,
    GetOrderView,
    TrackOrderView,
    CancelOrderView,
)

urlpatterns = [
    path('', GetOrdersView.as_view(), name='get_orders'),   # GET: list user/admin orders
    path('create/', CreateOrderView.as_view(), name='create_order'),  # POST: checkout/cart → order
    path('<int:order_id>/', GetOrderView.as_view(), name='get_order'),  # GET: single order
    path('<int:order_id>/track/', TrackOrderView.as_view(), name='track_order'),  # GET: tracking events
    path('<int:order_id>/cancel/', CancelOrderView.as_view(), name='cancel_order'),  # POST/PUT: cancel order
]
