"""Catalog API: public reading, writing only for the shop staff."""
from rest_framework import viewsets

from shop.models import Product
from shop.permissions import IsStaffOrReadOnly
from shop.serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsStaffOrReadOnly]
    lookup_field = "sku"
