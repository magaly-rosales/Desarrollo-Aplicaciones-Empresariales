from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from orders.serializers import OrderCreateSerializer, OrderSerializer
from orders.services import create_order
from shop.domain import CartError, InvalidQuantity, OutOfStock, UnknownProduct

ERROR_STATUS = {UnknownProduct: 404, OutOfStock: 409, InvalidQuantity: 400}


class OrderListCreateView(APIView):
    """GET: only the orders of the logged user. POST {items: [{sku, qty}]}: creates the order."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            order = create_order(request.user, serializer.validated_data["items"])
        except CartError as exc:
            code = next((c for cls, c in ERROR_STATUS.items() if isinstance(exc, cls)), 400)
            return Response({"error": type(exc).__name__, "detail": str(exc)}, status=code)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    """GET /api/orders/<id>/: only among the orders of the logged user, so someone else's order is 404."""

    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items__product")
