"""JWT: the token is issued, travels in Authorization: Bearer and can be refreshed."""
from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APITestCase


class JwtTests(APITestCase):
    def setUp(self):
        cache.clear()  # the login rate is counted in the cache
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


class AuditTests(APITestCase):
    """Fixes from the security audit."""

    def setUp(self):
        cache.clear()
        User.objects.create_user("cliente1", password="test-pass")

    def obtain(self, password="test-pass"):
        return self.client.post("/api/auth/token/", {"username": "cliente1", "password": password}, format="json")

    def test_refresh_rotation_blacklists_the_old_refresh(self):
        old = self.obtain().json()["refresh"]
        first = self.client.post("/api/auth/token/refresh/", {"refresh": old}, format="json")
        again = self.client.post("/api/auth/token/refresh/", {"refresh": old}, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertIn("refresh", first.json())  # a new refresh comes with every refresh
        self.assertEqual(again.status_code, 401)

    def test_logout_blacklists_the_refresh(self):
        tokens = self.obtain().json()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        self.assertEqual(self.client.post("/api/auth/logout/", {"refresh": tokens["refresh"]}, format="json").status_code, 205)
        self.client.credentials()
        after = self.client.post("/api/auth/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(after.status_code, 401)

    def test_too_many_login_attempts_are_throttled(self):
        codes = [self.obtain("bad").status_code for _ in range(11)]
        self.assertEqual(codes[:10], [401] * 10)
        self.assertEqual(codes[10], 429)
