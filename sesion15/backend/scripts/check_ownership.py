"""Check, from outside, that a user cannot read another user's order (it must answer 404).

Usage (with the server running; the owner must have at least one order):
    python scripts/check_ownership.py --owner magaly:CLAVE --other cliente1:CLAVE
"""
import argparse
import json
import os
import urllib.error
import urllib.request

API = os.environ.get("API_URL", "http://127.0.0.1:8000/api")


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
        raw = error.read()
        return error.code, json.loads(raw) if raw else None
    except urllib.error.URLError:
        raise SystemExit(f"No hay servidor en {API}: levanta python manage.py runserver") from None


def login(credentials):
    username, password = credentials.split(":", 1)
    status, data = call("POST", "/auth/token/", body={"username": username, "password": password})
    if status != 200:
        raise SystemExit(f"No se pudo ingresar como {username} (HTTP {status})")
    return username, data["access"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--owner", required=True, help="usuario:clave del dueño del pedido")
    parser.add_argument("--other", required=True, help="usuario:clave de otro usuario")
    args = parser.parse_args()
    owner, owner_token = login(args.owner)
    other, other_token = login(args.other)

    _, orders = call("GET", "/orders/", owner_token)
    if not orders:
        raise SystemExit(f"{owner} no tiene pedidos: crea uno primero")
    order_id = orders[0]["id"]

    status_owner, _ = call("GET", f"/orders/{order_id}/", owner_token)
    status_other, body_other = call("GET", f"/orders/{order_id}/", other_token)
    _, other_list = call("GET", "/orders/", other_token)
    ids = [order["id"] for order in other_list]

    print(f"Pedido #{order_id} pertenece a {owner}")
    print(f"GET /orders/{order_id}/ con el token de {owner:<10} -> {status_owner}")
    print(f"GET /orders/{order_id}/ con el token de {other:<10} -> {status_other} {body_other}")
    print(f"GET /orders/ de {other}: ids {ids} (incluye #{order_id}: {'SÍ' if order_id in ids else 'NO'})")


if __name__ == "__main__":
    main()
