"""Check, from outside, which status code each resource answers with and without a session.

Usage (with the server running):
    python scripts/check_permissions.py --customer cliente1:CLAVE --staff magaly:CLAVE
"""
import argparse
import json
import os
import urllib.error
import urllib.request

API = os.environ.get("API_URL", "http://127.0.0.1:8000/api")
NEW = {"sku": "TST-01", "name": "Producto de prueba", "price": "10.00", "stock": 1}


def call(method, path, token=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(f"{API}{path}", data=data, method=method)
    request.add_header("Content-Type", "application/json")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request) as response:
            raw = response.read()
            return response.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as error:
        return error.code, None


def login(credentials):
    username, password = credentials.split(":", 1)
    status, data = call("POST", "/auth/token/", body={"username": username, "password": password})
    if status != 200:
        raise SystemExit(f"No se pudo ingresar como {username} (HTTP {status})")
    return data["access"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--customer", required=True, help="usuario:clave de un cliente (sin is_staff)")
    parser.add_argument("--staff", required=True, help="usuario:clave del personal (is_staff)")
    args = parser.parse_args()
    who = {"sin sesión": None, "cliente": login(args.customer), "personal": login(args.staff)}

    checks = [
        ("GET", "/products/", None),
        ("POST", "/products/", NEW),
        ("PATCH", "/products/TST-01/", {"stock": 2}),
        ("DELETE", "/products/TST-01/", None),
        ("GET", "/orders/", None),
    ]
    print(f"{'Petición':<28}{'sin sesión':>12}{'cliente':>10}{'personal':>10}")
    print("-" * 60)
    for method, path, body in checks:
        codes = []
        for name, token in who.items():
            # the staff runs last, so the test product exists only for its PATCH and DELETE
            status, _ = call(method, path, token, body)
            codes.append(str(status))
        print(f"{method + ' ' + path:<28}{codes[0]:>12}{codes[1]:>10}{codes[2]:>10}")


if __name__ == "__main__":
    main()
