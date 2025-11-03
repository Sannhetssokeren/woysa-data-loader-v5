import asyncio
from database_config import DatabaseConnection
from models import Supplier, Product, Order
from loader import Loader # Импортируем Loader из проекта "Асинхронное программирование"
from data_mapper import map_order_to_odt, map_supplier_to_odt, map_product_to_odt

# Используем SQLite файл для постоянного хранения данных
DATABASE_URL = "sqlite:///shop.db"

# Создаем подключение
db_conn = DatabaseConnection(DATABASE_URL)

# Создаем таблицы в БД
db_conn.create_tables()
print("Таблицы созданы.")

# --- Демонстрация работы с БД и ODT ---

# 1. Загрузка данных с woysa.club (асинхронно)
print("\n--- Загрузка данных с WoysaClub ---")
loader = Loader()

# Пример: загрузим данные для нескольких категорий
categories_to_load = [100, 10000] # Пример ID категорий из прошлого задания
print(f"Пытаемся загрузить данные для категорий: {categories_to_load}")

# Получаем RAW данные (это будет список словарей)
raw_data_from_api = asyncio.run(loader.get_data(categories_to_load, skip=0, max_concurrent_requests=2))
print(f"Получено {len(raw_data_from_api) if raw_data_from_api else 0} записей из API.")

# 2. Сохранение данных в БД
print("\n--- Сохранение данных в БД ---")
session = db_conn.get_session()
try:
    # Предположим, что каждая запись в raw_data_from_api может быть заказом
    # и имеет поля, которые можно сопоставить с Order, Product, Supplier
    for item in raw_data_from_api:
        # --- Создание/поиск Supplier ---
        # Используем id_cat из API как идентификатор поставщика
        supplier_id_api = item.get('id_cat') # Пример поля из API
        if supplier_id_api:
            # Проверяем, существует ли уже поставщик с таким id_cat
            supplier = session.query(Supplier).filter(Supplier.name == f"Supplier_{supplier_id_api}").first()
            if not supplier:
                # Если нет, создаем нового
                supplier = Supplier(name=f"Supplier_{supplier_id_api}", contact_info="API Contact Info")
                session.add(supplier)
                session.flush() # Получаем id нового поставщика
            supplier_id = supplier.id
        else:
            supplier_id = 1 # Значение по умолчанию или обработка ошибки

        # --- Создание/поиск Product ---
        # Используем name из API как имя товара
        product_name = item.get('name') # Пример поля из API
        if product_name:
            # Проверяем, существует ли уже товар с таким именем
            product = session.query(Product).filter(Product.name == product_name).first()
            if not product:
                # Если нет, создаем новый, связанный с поставщиком
                # Используем price из API как цену (если есть)
                price = item.get('price', 0.0) # Пример поля из API
                product = Product(name=product_name, description="API Product", price=price, supplier_id=supplier_id)
                session.add(product)
                session.flush() # Получаем id нового товара
            product_id = product.id
        else:
            product_id = 1 # Значение по умолчанию или обработка ошибки

        # --- Создание Order ---
        # Используем id из API как order_number и sum_sale как total_amount
        order_id_api = item.get('id') # Пример поля из API
        total_amount_api = item.get('sum_sale') # Пример поля из API
        if order_id_api and total_amount_api:
            # Проверяем, существует ли уже заказ с таким order_number
            order = session.query(Order).filter(Order.order_number == str(order_id_api)).first()
            if not order:
                # Если нет, создаем новый, связанный с товаром
                order = Order(order_number=str(order_id_api), customer_name="API Customer", total_amount=total_amount_api, product_id=product_id)
                session.add(order)
            else:
                print(f"Заказ с order_number '{order_id_api}' уже существует, пропускаем.")
        else:
            print(f"Пропускаем запись API без id или sum_sale: {item}")

    session.commit()
    print("Данные из API сохранены в БД (поставщики, товары, заказы).")
except Exception as e:
    session.rollback()
    print(f"Ошибка при сохранении данных из API: {e}")
finally:
    session.close()

# 3. Получение данных из БД и вывод на экран
print("\n--- Чтение данных из БД ---")
session = db_conn.get_session()
try:
    # Получаем все заказы
    orders_from_db = session.query(Order).all()
    print(f"\n--- Найдено {len(orders_from_db)} заказов в БД ---")
    for o in orders_from_db:
        print(f"ORM Order: {o}")
        # Выведем связанную информацию (товар и поставщика)
        product_info = session.query(Product).filter(Product.id == o.product_id).first()
        supplier_info = session.query(Supplier).filter(Supplier.id == product_info.supplier_id).first() if product_info else None
        print(f"  -> Товар: {product_info}")
        print(f"  -> Поставщик: {supplier_info}")

except Exception as e:
    print(f"Ошибка при чтении данных из БД: {e}")
finally:
    session.close()

# 4. Преобразование ORM в ODT и вывод на экран
print("\n--- Преобразование ORM -> ODT и вывод ---")
session = db_conn.get_session()
try:
    # Получаем все заказы
    orders_from_db = session.query(Order).all()
    print(f"\n--- Преобразование {len(orders_from_db)} заказов в ODT ---")
    for o in orders_from_db:
        # Преобразуем ORM Order в ODT Order
        odt_order = map_order_to_odt(o)
        print(f"ODT Order: {odt_order}")

    # Получаем все товары
    products_from_db = session.query(Product).all()
    print(f"\n--- Преобразование {len(products_from_db)} товаров в ODT ---")
    for p in products_from_db:
        # Преобразуем ORM Product в ODT Product
        odt_product = map_product_to_odt(p)
        print(f"ODT Product: {odt_product}")

    # Получаем всех поставщиков
    suppliers_from_db = session.query(Supplier).all()
    print(f"\n--- Преобразование {len(suppliers_from_db)} поставщиков в ODT ---")
    for s in suppliers_from_db:
        # Преобразуем ORM Supplier в ODT Supplier
        odt_supplier = map_supplier_to_odt(s)
        print(f"ODT Supplier: {odt_supplier}")

except Exception as e:
    print(f"Ошибка при преобразовании ORM в ODT: {e}")
finally:
    session.close()

print("\n--- Демонстрация завершена ---")