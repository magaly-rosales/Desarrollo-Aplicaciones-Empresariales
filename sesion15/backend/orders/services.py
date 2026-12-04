"""Order creation: the server decides prices, totals and stock."""
from django.db import transaction

from orders.models import Order, OrderItem
from shop.domain import Product as ProductData
from shop.impl import cart as cart_module
from shop.models import Product


@transaction.atomic
def create_order(user, lines):
    """lines = [{"sku": str, "qty": int}, ...]. Raises CartError subclasses on bad input or stock."""
    skus = {line["sku"] for line in lines}
    # select_for_update locks the rows until the transaction ends (two orders at once wait in line)
    products = {p.sku: p for p in Product.objects.select_for_update().filter(sku__in=skus)}
    catalog = {sku: ProductData(p.sku, p.name, p.price, p.stock) for sku, p in products.items()}

    cart = cart_module.Cart(catalog)
    for line in lines:
        cart.add(line["sku"], line["qty"])  # UnknownProduct / InvalidQuantity / OutOfStock

    order = Order.objects.create(user=user, total=cart.total())
    for line in cart.lines():
        product = products[line.sku]
        OrderItem.objects.create(order=order, product=product, quantity=line.qty, unit_price=line.unit_price)
        product.stock -= line.qty
        product.save(update_fields=["stock"])
    return order
