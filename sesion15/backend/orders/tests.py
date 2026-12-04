"""Last-unit case: two orders in a row for the same product when only one unit is left."""
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from orders.models import Order
from shop.models import Product


class LastUnitTests(APITestCase):
    def setUp(self):
        self.product = Product.objects.create(sku="PAD-01", name="Mousepad", price="8.45", stock=1)
        user = User.objects.create_user("cliente1", password="test-pass")
        access = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.payload = {"items": [{"sku": "PAD-01", "qty": 1}]}

    def test_second_order_for_last_unit_is_rejected(self):
        first = self.client.post("/api/orders/", self.payload, format="json")
        second = self.client.post("/api/orders/", self.payload, format="json")

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(second.json()["error"], "OutOfStock")
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 0)  # never below zero
        self.assertEqual(Order.objects.count(), 1)  # the rejected order leaves nothing behind

    def test_price_comes_from_the_catalog(self):
        payload = {"items": [{"sku": "PAD-01", "qty": 1, "price": "0.01"}]}
        response = self.client.post("/api/orders/", payload, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["items"][0]["unit_price"], "8.45")

    def test_orders_require_authentication(self):
        self.client.credentials()
        self.assertEqual(self.client.get("/api/orders/").status_code, 401)


class OwnershipTests(APITestCase):
    """One user must never read another user's order: it answers 404, as if it did not exist."""

    def setUp(self):
        product = Product.objects.create(sku="MOU-01", name="Mouse", price="39.90", stock=10)
        self.owner = User.objects.create_user("magaly", password="x")
        self.other = User.objects.create_user("cliente1", password="x")
        self.order = Order.objects.create(user=self.owner, total="47.08")
        self.order.items.create(product=product, quantity=1, unit_price="39.90")

    def login_as(self, user):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(user).access_token}")

    def test_owner_can_read_the_order(self):
        self.login_as(self.owner)
        self.assertEqual(self.client.get(f"/api/orders/{self.order.pk}/").status_code, 200)

    def test_someone_else_gets_404(self):
        self.login_as(self.other)
        self.assertEqual(self.client.get(f"/api/orders/{self.order.pk}/").status_code, 404)

    def test_list_only_shows_own_orders(self):
        self.login_as(self.other)
        self.assertEqual(self.client.get("/api/orders/").json(), [])
