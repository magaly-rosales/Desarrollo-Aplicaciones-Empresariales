"""JWT: the token is issued, travels in Authorization: Bearer and can be refreshed."""
from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class JwtTests(APITestCase):
    def setUp(self):
        User.objects.create_user("cliente1", password="test-pass")

    def obtain(self, password="test-pass"):
        return self.client.post("/api/auth/token/", {"username": "cliente1", "password": password}, format="json")

    def test_login_returns_access_refresh_and_user(self):
        response = self.obtain()
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.json())
        self.assertIn("refresh", response.json())
        self.assertEqual(response.json()["user"]["username"], "cliente1")

    def test_wrong_password_is_401(self):
        self.assertEqual(self.obtain("bad").status_code, 401)

    def test_refresh_gives_a_new_access_token(self):
        refresh = self.obtain().json()["refresh"]
        response = self.client.post("/api/auth/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.json())

    def test_orders_without_token_401_with_bearer_200(self):
        self.assertEqual(self.client.get("/api/orders/").status_code, 401)
        access = self.obtain().json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(self.client.get("/api/orders/").status_code, 200)

    def test_old_drf_token_scheme_is_rejected(self):
        access = self.obtain().json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {access}")
        self.assertEqual(self.client.get("/api/orders/").status_code, 401)
