from odt_models import ODTSupplier, ODTProduct, ODTOrder

# --- ORM -> ODT ---

def map_supplier_to_odt(orm_supplier):
    if orm_supplier is None:
        return None
    return ODTSupplier(
        id=orm_supplier.id,
        name=orm_supplier.name,
        contact_info=orm_supplier.contact_info
    )

def map_product_to_odt(orm_product):
    if orm_product is None:
        return None
    return ODTProduct(
        id=orm_product.id,
        name=orm_product.name,
        description=orm_product.description,
        price=orm_product.price,
        supplier_id=orm_product.supplier_id
    )

def map_order_to_odt(orm_order):
    if orm_order is None:
        return None
    return ODTOrder(
        id=orm_order.id,
        order_number=orm_order.order_number,
        customer_name=orm_order.customer_name,
        total_amount=orm_order.total_amount,
        product_id=orm_order.product_id
    )

# --- ODT -> ORM (для примера, если нужно обратно) ---
# def map_odt_supplier_to_orm(odt_supplier):
#     return Supplier(
#         id=odt_supplier.id,
#         name=odt_supplier.name,
#         contact_info=odt_supplier.contact_info
#     )
# И т.д. для Product и Order, если понадобится