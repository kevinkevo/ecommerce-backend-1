from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer, ApiResponseSerializer
from django.db.models import Q

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        response_data = {
            'success': True,
            'data': serializer.data,
            'message': 'Categories retrieved successfully',
        }
        return Response(ApiResponseSerializer(response_data).data)

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category__slug', 'brand', 'condition', 'warranty', 'in_stock', 'featured', 'on_sale']
    search_fields = ['name', 'description', 'tags', 'features']
    ordering_fields = ['price', 'name', 'rating', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.query_params.get('q', None)
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(tags__contains=[query]) |
                Q(features__contains=[query])
            )
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response_data = {
                'success': True,
                'data': serializer.data,
                'message': 'Products retrieved successfully',
                'meta': {
                    'page': self.paginator.page.number,
                    'limit': self.paginator.page.paginator.per_page,
                    'total': self.paginator.page.paginator.count,
                    'totalPages': self.paginator.page.paginator.num_pages,
                    'hasNext': self.paginator.page.has_next(),
                    'hasPrev': self.paginator.page.has_previous(),
                }
            }
            return Response(ApiResponseSerializer(response_data).data)
        serializer = self.get_serializer(queryset, many=True)
        response_data = {
            'success': True,
            'data': serializer.data,
            'message': 'Products retrieved successfully',
        }
        return Response(ApiResponseSerializer(response_data).data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        response_data = {
            'success': True,
            'data': serializer.data,
            'message': 'Product retrieved successfully',
        }
        return Response(ApiResponseSerializer(response_data).data)
    



from rest_framework import viewsets
from .models import HeroBanner
from .serializers import HeroBannerSerializer

class HeroBannerViewSet(viewsets.ModelViewSet):
    queryset = HeroBanner.objects.all()
    serializer_class = HeroBannerSerializer


