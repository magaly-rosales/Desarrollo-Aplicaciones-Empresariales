from django.urls import path

from shop import views
from shop.api_views import ProductDetailView, ProductListView

urlpatterns = [
    path("products/", ProductListView.as_view(), name="product-list"),
    path("products/<str:sku>/", ProductDetailView.as_view(), name="product-detail"),
    path("cart/", views.cart_detail),
    path("cart/items/", views.cart_add),
    path("cart/items/<str:sku>/", views.cart_remove),
    path("cart/coupon/", views.cart_coupon),
    path("cart/checkout/", views.cart_checkout),
    path("cart/audit/", views.cart_audit),
]
