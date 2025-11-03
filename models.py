from sqlalchemy import Column, String, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship # <-- Добавлен импорт relationship
from abstract_model import AbstractBaseModel

class Supplier(AbstractBaseModel):
    """
    Модель таблицы поставщиков.
    """
    __tablename__ = "suppliers"

    name = Column(String, index=True) # Название поставщика
    contact_info = Column(String)     # Контактная информация

    # Отношение: один поставщик может иметь много товаров
    products = relationship("Product", back_populates="supplier")

    def __repr__(self):
        return f"<Supplier(name='{self.name}', contact_info='{self.contact_info}')>"

class Product(AbstractBaseModel):
    """
    Модель таблицы товаров.
    """
    __tablename__ = "products"

    name = Column(String, index=True)    # Название товара
    description = Column(String)         # Описание
    price = Column(Float)                # Цена
    supplier_id = Column(Integer, ForeignKey("suppliers.id")) # Внешний ключ на поставщика

    # Отношение: товар принадлежит одному поставщику
    supplier = relationship("Supplier", back_populates="products")
    # Отношение: один товар может быть в нескольких заказах
    orders = relationship("Order", back_populates="product")

    def __repr__(self):
        return f"<Product(name='{self.name}', price={self.price})>"

class Order(AbstractBaseModel):
    """
    Модель таблицы заказов.
    """
    __tablename__ = "orders"

    order_number = Column(String, unique=True, index=True) # Номер заказа
    customer_name = Column(String)                         # Имя клиента
    total_amount = Column(Float)                           # Общая сумма
    product_id = Column(Integer, ForeignKey("products.id")) # Внешний ключ на товар

    # Отношение: заказ связан с одним товаром
    product = relationship("Product", back_populates="orders")

    def __repr__(self):
        return f"<Order(order_number='{self.order_number}', total_amount={self.total_amount})>"