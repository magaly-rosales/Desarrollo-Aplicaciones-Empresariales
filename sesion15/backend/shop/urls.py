from django.conf import settings
from django.urls import path
from rest_framework.routers import DefaultRouter

from shop import views
from shop.api_views import ProductViewSet

router = DefaultRouter(trailing_slash=True)
router.register("products", ProductViewSet, basename="product")

# Week-13 session cart: no authentication and no CSRF, so it is only published in development
# (settings.LEGACY_CART_API). The React shop uses /api/orders/ with JWT instead.
legacy_cart = [
    path("cart/", views.cart_detail),
    path("cart/items/", views.cart_add),
    path("cart/items/<str:sku>/", views.cart_remove),
    path("cart/coupon/", views.cart_coupon),
    path("cart/checkout/", views.cart_checkout),
    path("cart/audit/", views.cart_audit),
]

urlpatterns = (legacy_cart if settings.LEGACY_CART_API else []) + router.urls
