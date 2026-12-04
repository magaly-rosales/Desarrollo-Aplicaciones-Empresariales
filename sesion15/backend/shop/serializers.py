from decimal import Decimal

from rest_framework import serializers

from shop.models import Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "sku", "name", "price", "stock"]

    def validate_price(self, value):
        if value <= Decimal("0"):
            raise serializers.ValidationError("El precio debe ser mayor que cero.")
        return value
