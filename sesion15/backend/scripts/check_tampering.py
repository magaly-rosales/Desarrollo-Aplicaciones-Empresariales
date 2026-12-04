"""Send an order with a tampered total and price, and show what the API saved.

Usage (with the server running):
    python scripts/check_tampering.py --user cliente1:CLAVE --sku LAP-01
"""
import argparse
import json
import os
import urllib.error
import urllib.request

API = os.environ.get("API_URL", "http://127.0.0.1:8000/api")
FAKE = "0.01"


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", required=True, help="usuario:clave")
    parser.add_argument("--sku", default="LAP-01")
    args = parser.parse_args()
    username, password = args.user.split(":", 1)
    status, data = call("POST", "/auth/token/", body={"username": username, "password": password})
    if status != 200:
        raise SystemExit(f"No se pudo ingresar como {username} (HTTP {status})")
    token = data["access"]

    payload = {"total": FAKE, "items": [{"sku": args.sku, "qty": 1, "price": FAKE, "unit_price": FAKE}]}
    print("Enviado por el cliente:")
    print(" ", json.dumps(payload))
    status, order = call("POST", "/orders/", token, payload)
    print(f"Respuesta: HTTP {status}")
    if status != 201:
        print(" ", order)
        return
    _, saved = call("GET", f"/orders/{order['id']}/", token)
    line = saved["items"][0]
    print(f"Guardado por la API (GET /orders/{saved['id']}/):")
    print(f"  precio unitario: S/ {line['unit_price']}  (el cliente envió S/ {FAKE})")
    print(f"  total con IGV:   S/ {saved['total']}  (el cliente envió S/ {FAKE})")
    ignored = saved["total"] != FAKE and line["unit_price"] != FAKE
    print("Resultado:", "el servidor ignoró los valores manipulados" if ignored else "¡LA API GUARDÓ EL TOTAL DEL CLIENTE!")


if __name__ == "__main__":
    main()
