# Простые классы для передачи данных (ODT - Object Data Transfer)
# Они не зависят от SQLAlchemy и представляют собой чистые Python-объекты

class ODTSupplier:
    def __init__(self, id, name, contact_info):
        self.id = id
        self.name = name
        self.contact_info = contact_info

    def __repr__(self):
        return f"ODTSupplier(id={self.id}, name='{self.name}', contact_info='{self.contact_info}')"

class ODTProduct:
    def __init__(self, id, name, description, price, supplier_id):
        self.id = id
        self.name = name
        self.description = description
        self.price = price
        self.supplier_id = supplier_id # Ссылка на поставщика

    def __repr__(self):
        return f"ODTProduct(id={self.id}, name='{self.name}', price={self.price}, supplier_id={self.supplier_id})"

class ODTOrder:
    def __init__(self, id, order_number, customer_name, total_amount, product_id):
        self.id = id
        self.order_number = order_number
        self.customer_name = customer_name
        self.total_amount = total_amount
        self.product_id = product_id # Ссылка на товар

    def __repr__(self):
        return f"ODTOrder(id={self.id}, order_number='{self.order_number}', total_amount={self.total_amount}, product_id={self.product_id})"