# Lab 14 — Componentes de una aplicación de comercio electrónico

Desarrollo de Aplicaciones Empresariales · 4-C24-A · Tecsup  
Tienda con **Django + Django REST Framework** (`backend/`) y **React + Vite** (`frontend/`), a partir del proyecto de la semana 13.

## Puesta en marcha

```bash
# Backend (http://127.0.0.1:8000)
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_shop
python manage.py createsuperuser
python manage.py runserver

# Frontend (http://localhost:5173)
cd frontend
npm install
npm run dev
```

Pruebas: `python manage.py test` (carrito de la semana 13 + pedidos de la semana 14).

## API

| Método y ruta | Protección | Qué hace |
|---|---|---|
| `POST /api/auth/login/` | Pública | Valida con `authenticate` y responde `{token, user}` o 400 |
| `GET /api/auth/me/` | `IsAuthenticated` | Identidad del usuario del token |
| `POST /api/auth/logout/` | `IsAuthenticated` | Borra el token en el servidor |
| `GET /api/products/` y `/api/products/<sku>/` | Pública | Catálogo y detalle |
| `GET /api/orders/` | `IsAuthenticated` | Solo los pedidos del usuario identificado |
| `POST /api/orders/` `{items: [{sku, qty}]}` | `IsAuthenticated` | Crea el pedido: 201, 400, 404 o 409 |

## Tabla servidor / cliente

| Pieza | Servidor (Django) | Cliente (React) |
|---|---|---|
| Base de datos | `Product`, `Order`, `OrderItem`, `Token` | — |
| Admin | `Order` con sus `OrderItem` como inline | — |
| Ingreso | `LoginView` + `LoginSerializer` (valida con `authenticate`) | `api/auth.js`, `LoginPage` (formulario controlado y error) |
| Identidad | `TokenAuthentication`, `MeView` | `AuthContext` + `useAuth`: token y usuario en estado y `localStorage`; header con nombre y Salir |
| Rutas protegidas | `IsAuthenticated` en `/api/orders/` (la protección real) | `ProtectedRoute` (solo oculta la pantalla) |
| Catálogo | `ProductListView`, `ProductDetailView` | `CatalogPage`, `ProductDetailPage`, `ProductCard` |
| Carrito | — (no se guarda en el servidor) | `CartContext` + `useCart` con `useReducer` y `localStorage` |
| Precio | Única fuente: el catálogo (`Product.price`) | Solo lo muestra; nunca lo envía |
| Total | Definitivo: `services.create_order` con las reglas del carrito de la semana 13 (IGV 18 %) | Provisional en `CartPage` |
| Stock | Se descuenta al crear el pedido, dentro de una transacción | Solo limita cuánto se puede agregar |
| Pedidos | `OrderListCreateView` | `api/orders.js`, `CartPage` (confirmar), `OrdersPage` |

## Dónde vive el carrito y por qué

El carrito vive en el **cliente**, en un `CartContext` (React Context + `useReducer`) que envuelve toda la aplicación en `main.jsx`. Cada cambio se copia a **`localStorage`** (`shop.cart`).

- **Un solo estado compartido:** catálogo, detalle, header (contador) y pantalla del carrito leen y cambian el mismo carrito con el hook `useCart`. No hay copias por pantalla, así que no se pierden artículos al navegar.
- **Sobrevive a la recarga:** al iniciar, el reducer lee `localStorage`, y un `useEffect` lo vuelve a guardar en cada cambio.
- **Funciona sin sesión:** se puede llenar el carrito antes de ingresar; solo para confirmar el pedido se pide el login.
- **No es la fuente de verdad:** el carrito guarda precio y stock solo para mostrarlos. Al confirmar se envían únicamente `sku` y `qty`; el servidor vuelve a leer precio y stock. Por eso el total de la pantalla del carrito está marcado como **provisional**.

## Caso de la última unidad

Se dejó el Mousepad (`PAD-01`) con stock 1 y se hicieron dos pedidos seguidos del mismo producto:

| Pedido | Respuesta de la API | Interfaz |
|---|---|---|
| 1.º | `201 Created`, stock pasa a 0 | Pedido creado y carrito vacío |
| 2.º | `409 Conflict` `{"error": "OutOfStock", "detail": "SKU 'PAD-01': have 0, want 1, stock 0"}` | Recuadro rojo «Sin stock suficiente…»; el carrito se conserva |

Queda cubierto por `orders/tests.py` (`test_second_order_for_last_unit_is_rejected`): el segundo pedido recibe 409, el stock nunca baja de cero y el pedido rechazado no deja registros.

## ¿Cuándo se descuenta el stock?

**Al crear el pedido** (paso 10 de la guía), no al pagarlo.

- **A favor:** quien confirma primero se queda con la unidad; nadie paga algo que ya no existe; el stock que ve el catálogo es real.
- **En contra:** un pedido que nunca se paga deja la unidad bloqueada. En la semana 16 (pasarela de pago) haría falta liberar el stock de los pedidos `pending` vencidos o cancelados, por ejemplo pasándolos a `cancelled` y devolviendo las unidades.

La alternativa, descontar al pagar, evita bloquear stock, pero permite que dos personas lleguen a pagar la misma última unidad y obliga a reembolsar a una.

## ¿Y si los dos pedidos llegan a la vez?

Sin protección, las dos peticiones podrían leer `stock = 1` al mismo tiempo, aprobar las dos y dejar el stock en −1 (o vender dos veces la misma unidad).

En `orders/services.py` `create_order` corre en **`transaction.atomic`** y lee los productos con **`select_for_update()`**. La segunda petición espera a que la primera termine; cuando por fin lee, ya ve `stock = 0` y responde 409. Como respaldo, `stock` es `PositiveIntegerField`, así que la base de datos rechaza un número negativo.

Para que esto funcione con concurrencia real hace falta una base de datos con bloqueo por fila, como **PostgreSQL** o **MySQL**. SQLite bloquea la base completa al escribir y no respeta `select_for_update`. También se podría usar una actualización condicional: `Product.objects.filter(sku=..., stock__gte=qty).update(stock=F("stock") - qty)`, y si no actualiza ninguna fila, rechazar el pedido.

## Estructura

```
sesion14/
├── backend/
│   ├── accounts/        # login, me, logout (token)
│   ├── orders/          # Order, OrderItem, servicios, API y pruebas
│   ├── shop/            # catálogo y carrito de la semana 13
│   └── config/          # settings, urls
└── frontend/
    └── src/
        ├── api/         # client, auth, products, orders
        ├── context/     # AuthContext, CartContext
        ├── hooks/       # useAuth, useCart
        ├── components/  # Header, ProductCard, ProtectedRoute
        └── pages/       # Catalog, ProductDetail, Cart, Login, Orders
```
