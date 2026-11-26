"""Order cart handling, tax/bill calculations, 

and database interactions for checkout and order history."""
from database import create_order_record, get_all_orders, get_order_items

TAX_RATE = 0.14  # 14% VAT


def calculate_bill_totals(cart_items, tax_rate=TAX_RATE):

    subtotal = 0.0
    for item in cart_items:
        subtotal += float(item["price"]) * int(item["quantity"])

    tax_amount = round(subtotal * tax_rate, 2)
    grand_total = round(subtotal + tax_amount, 2)
    return round(subtotal, 2), tax_amount, grand_total


def add_item_to_cart(cart_items, product, qty):

    product_id, name, _category, price, stock_qty = product
    qty = int(qty)

    if qty <= 0:
        raise ValueError("الكمية المطلوبة لازم تكون أكبر من صفر")

    for entry in cart_items:
        if entry["product_id"] == product_id:
            new_qty = entry["quantity"] + qty
            if new_qty > stock_qty:
                raise ValueError(f"المتاح في المخزن {stock_qty} فقط للصنف «{name}»")
            entry["quantity"] = new_qty
            entry["line_total"] = round(new_qty * float(price), 2)
            return cart_items

    if qty > stock_qty:
        raise ValueError(f"المتاح في المخزن {stock_qty} فقط للصنف «{name}»")

    new_entry = {
        "product_id": product_id,
        "name": name,
        "price": float(price),
        "quantity": qty,
        "line_total": round(float(price) * qty, 2),
    }
    cart_items.append(new_entry)
    return cart_items


def checkout_order(customer_name, cart_items):

    if not cart_items:
        raise ValueError("السلة فارغة؛ أضف صنفاً واحداً على الأقل لإتمام الطلب")

    clean_customer = (
        customer_name.strip() if customer_name and customer_name.strip() else "Walk-in"
    )
    subtotal, tax, total = calculate_bill_totals(cart_items)

    order_id = create_order_record(
        customer_name=clean_customer,
        subtotal=subtotal,
        tax=tax,
        total=total,
        items=cart_items,
    )

    unique_items = {item["name"] for item in cart_items}
    return (order_id, clean_customer, subtotal, tax, total, len(unique_items))


def list_orders():

    return get_all_orders()


def list_order_details(order_id):

    return get_order_items(order_id)
