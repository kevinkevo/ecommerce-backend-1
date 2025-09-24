from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, CategoryViewSet,HeroBannerViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r"banners", HeroBannerViewSet, basename="banner")

urlpatterns = [
    path('', include(router.urls)),
]