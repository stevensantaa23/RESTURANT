

from database import (
    add_product,
    get_all_products,
    update_product,
    delete_product,
    search_products,
)


def check_product_data(name, category, price, quantity):

    clean_name = name.strip()
    clean_category = category.strip()

    if not clean_name or not clean_category:
        raise ValueError("اسم الصنف والتصنيف مطلوبين")
    if price <= 0:
        raise ValueError("السعر لازم يكون أكبر من صفر")
    if quantity < 0:
        raise ValueError("الكمية مينفعش تكون سالبة")

    return clean_name, clean_category


def add_menu_product(name, category, price, quantity):

    clean_name, clean_category = check_product_data(name, category, price, quantity)
    add_product(clean_name, clean_category, price, quantity)


def show_products():

    return get_all_products()


def search_menu_products(search_text):

    return search_products(search_text.strip())


def edit_menu_product(product_id, name, category, price, quantity):

    if product_id <= 0:
        raise ValueError("رقم المنتج غير صحيح")

    clean_name, clean_category = check_product_data(name, category, price, quantity)
    update_product(product_id, clean_name, clean_category, price, quantity)


def remove_menu_product(product_id):

    if product_id <= 0:
        raise ValueError("رقم المنتج غير صحيح")

    delete_product(product_id)
