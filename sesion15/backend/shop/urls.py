from django.urls import path
from rest_framework.routers import DefaultRouter

from shop import views
from shop.api_views import ProductViewSet

router = DefaultRouter(trailing_slash=True)
router.register("products", ProductViewSet, basename="product")

urlpatterns = [
    path("cart/", views.cart_detail),
    path("cart/items/", views.cart_add),
    path("cart/items/<str:sku>/", views.cart_remove),
    path("cart/coupon/", views.cart_coupon),
    path("cart/checkout/", views.cart_checkout),
    path("cart/audit/", views.cart_audit),
] + router.urls
