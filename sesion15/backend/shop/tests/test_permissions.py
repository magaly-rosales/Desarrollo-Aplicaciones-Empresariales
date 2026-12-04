"""Catalog permissions: public reading, writing only for is_staff."""
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from shop.models import Product

NEW_PRODUCT = {"sku": "CAM-01", "name": "Cámara web", "price": "99.90", "stock": 5}


class ProductPermissionTests(APITestCase):
    def setUp(self):
        Product.objects.create(sku="MOU-01", name="Mouse", price="39.90", stock=20)
        self.customer = User.objects.create_user("cliente1", password="x")
        self.staff = User.objects.create_user("vendedor", password="x", is_staff=True)

    def login_as(self, user):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(user).access_token}")

    def test_anyone_can_read_the_catalog(self):
        self.assertEqual(self.client.get("/api/products/").status_code, 200)
        self.assertEqual(self.client.get("/api/products/MOU-01/").status_code, 200)

    def test_anonymous_cannot_create(self):
        self.assertEqual(self.client.post("/api/products/", NEW_PRODUCT, format="json").status_code, 401)

    def test_customer_with_token_cannot_write(self):
        self.login_as(self.customer)
        self.assertEqual(self.client.post("/api/products/", NEW_PRODUCT, format="json").status_code, 403)
        self.assertEqual(self.client.patch("/api/products/MOU-01/", {"price": "0.01"}, format="json").status_code, 403)
        self.assertEqual(self.client.delete("/api/products/MOU-01/").status_code, 403)

    def test_staff_can_create_edit_and_delete(self):
        self.login_as(self.staff)
        self.assertEqual(self.client.post("/api/products/", NEW_PRODUCT, format="json").status_code, 201)
        self.assertEqual(self.client.patch("/api/products/CAM-01/", {"stock": 7}, format="json").status_code, 200)
        self.assertEqual(self.client.delete("/api/products/CAM-01/").status_code, 204)
