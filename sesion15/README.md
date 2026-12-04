# Lab 15 — Seguridad de la tienda: JWT, permisos y auditoría

Desarrollo de Aplicaciones Empresariales · 4-C24-A · Tecsup  
Parte del proyecto de la semana 14 (`backend/` Django + DRF, `frontend/` React + Vite).

## Puesta en marcha

```bash
# Backend (http://127.0.0.1:8000)
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # y poner una DJANGO_SECRET_KEY propia
python manage.py migrate
python manage.py runserver

# Frontend (http://localhost:5173)
cd frontend
copy .env.example .env
npm install
npm run dev
```

Pruebas: `python manage.py test`. Comprobaciones contra el servidor encendido:

```bash
python scripts/check_permissions.py --customer cliente1:CLAVE --staff magaly:CLAVE
python scripts/check_ownership.py   --owner magaly:CLAVE --other cliente1:CLAVE
python scripts/check_tampering.py   --user cliente1:CLAVE --sku CAB-01
```

## Autenticación con JWT

| Ruta | Qué hace |
|---|---|
| `POST /api/auth/token/` | `{username, password}` → `{access, refresh, user}` · 401 si falla · 429 tras 10 intentos/min |
| `POST /api/auth/token/refresh/` | `{refresh}` → `{access, refresh}` nuevos; el refresh anterior queda en lista negra |
| `POST /api/auth/logout/` | `{refresh}` → 205; el refresh queda en lista negra |
| `GET /api/auth/me/` | Identidad del usuario del token |

- Access de **5 minutos** (`JWT_ACCESS_MINUTES`), refresh de 1 día, cabecera `Authorization: Bearer`.
- Permiso por defecto `IsAuthenticated`: un recurso es público solo si lo declara.
- En React el token vive **solo** en `src/api/client.js`. Un interceptor de petición lo agrega a todas las llamadas; uno de respuesta, ante un 401, renueva el access una sola vez (compartido entre peticiones simultáneas) y repite la llamada. Si el refresh también falla, cierra la sesión y lleva al login.

## Permisos por recurso (comprobados desde fuera)

| Petición | Sin sesión | Cliente | Personal (`is_staff`) |
|---|---|---|---|
| `GET /api/products/` | 200 | 200 | 200 |
| `POST /api/products/` | 401 | 403 | 201 |
| `PATCH /api/products/<sku>/` | 401 | 403 | 200 |
| `DELETE /api/products/<sku>/` | 401 | 403 | 204 |
| `GET /api/orders/` | 401 | 200 (solo los suyos) | 200 (solo los suyos) |
| `GET /api/orders/<id>/` de otro usuario | 401 | 404 | 404 |

## Informe de auditoría

Lista de comprobación aplicada a la tienda. Estado: ✅ cumple o se corrigió · ⏳ pendiente.

| # | Comprobación | Hallazgo | Corrección aplicada | Estado |
|---|---|---|---|---|
| 1 | Autenticación por token en la API | Token simple de DRF, sin caducidad | JWT con SimpleJWT: access de 5 min y refresh de 1 día | ✅ |
| 2 | Recursos con identidad exigen token | El permiso por defecto era `AllowAny` | Por defecto `IsAuthenticated`; solo el catálogo y el login son públicos | ✅ |
| 3 | Escritura de productos solo para el personal | No existía escritura; si se agregaba, cualquier token podía usarla | `ModelViewSet` con `IsStaffOrReadOnly`: el cliente recibe 403 | ✅ |
| 4 | Acceso a datos ajenos (IDOR) | No había ruta de detalle de pedido | `/api/orders/<id>/` busca solo entre los pedidos del usuario: un pedido ajeno da 404 | ✅ |
| 5 | Total y precio calculados por el servidor | La API ya ignoraba `total` y `price` del cliente (desde el lab 14) | Sin cambios en la vista; se agregaron prueba y script que lo demuestran | ✅ |
| 6 | Claves fuera del código | `SECRET_KEY` con valor por defecto escrito; CORS y URL del API escritos a mano | Todo pasa a `.env` (ignorado por Git), con `.env.example` en el repo; el servidor no arranca sin `DJANGO_SECRET_KEY` | ✅ |
| 7 | Secretos en el cliente | `VITE_*` se empaqueta en el JS del navegador | Solo `VITE_API_URL` (dato público); ningún secreto en el frontend | ✅ |
| 8 | Token en un solo lugar del cliente | El token pasaba por el contexto y los componentes | Solo `src/api/client.js` lo conoce; los componentes nunca lo ven; ningún `console.log` | ✅ |
| 9 | Caducidad del token | Al vencer, las pantallas fallaban | Interceptor: 401 → refresh → reintento; si falla, logout y login con aviso | ✅ |
| 10 | Cierre de sesión real | Al salir, el refresh seguía valiendo un día | `/api/auth/logout/` lo pone en lista negra; además rotación de refresh | ✅ |
| 11 | Fuerza bruta en el login | Intentos ilimitados | Throttling: 10 intentos por minuto por IP → 429; límites generales anon y user | ✅ |
| 12 | Contraseñas débiles | No había validadores | `AUTH_PASSWORD_VALIDATORS`: mínimo 8, no comunes, no solo números, no parecida al usuario | ✅ |
| 13 | Endpoints sin auth ni CSRF | El carrito de la semana 13 (`/api/cart/*`, `csrf_exempt`) permitía pagar y bajar stock sin identidad | Solo se publica con `DEBUG=True`; en producción no existe | ✅ |
| 14 | Configuración de producción | `check --deploy` reportaba HTTPS, HSTS, cookies y clickjacking | Bloque `if not DEBUG` con HTTPS, HSTS, cookies seguras, `X-Frame-Options` y `SecurityMiddleware`: sin avisos | ✅ |
| 15 | CORS | Orígenes escritos en el código | Lista blanca desde `CORS_ALLOWED_ORIGINS` | ✅ |
| 16 | Ruta del admin predecible | `/admin/` fijo | Configurable con `DJANGO_ADMIN_URL` | ✅ |
| 17 | Almacenamiento del token en el navegador | `sessionStorage` es legible por JavaScript: un XSS podría robar el refresh | Se pasó de `localStorage` a `sessionStorage` (muere con la pestaña) y React escapa la salida | ⏳ Pendiente: refresh en cookie `httpOnly` + `SameSite` |
| 18 | Concurrencia sobre el stock | `select_for_update` no bloquea por fila en SQLite | Transacción atómica y `PositiveIntegerField` como respaldo | ⏳ Pendiente: PostgreSQL en producción |
| 19 | Dependencias vulnerables | Versiones con rango abierto, sin revisión | — | ⏳ Pendiente: fijar versiones y correr `pip-audit` y `npm audit` en CI |
| 20 | Registro de eventos de seguridad | No se registran logins fallidos ni 403 | — | ⏳ Pendiente: `LOGGING` con los intentos rechazados |

**Resultado:** 16 comprobaciones cumplidas o corregidas y 4 pendientes con su plan. Hay 85 pruebas automáticas en verde y `python manage.py check --deploy` con `DJANGO_DEBUG=False` no reporta problemas.

## Comprobación de claves antes de subir

```bash
git ls-files sesion15 | findstr /i ".env"                          # solo los .env.example
git log -p -- sesion15 | findstr /c:"DJANGO_SECRET_KEY="           # solo el valor de ejemplo
```
