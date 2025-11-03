import asyncio
import aiohttp
import numpy as np
from model import Model

class Loader(Model):
    """
    Класс для асинхронного получения данных с сайта woysa.club.
    Наследуется от Model и реализует его абстрактные методы.
    Реализует паттерн Singleton.
    """
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Loader, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        # Инициализируем только один раз, даже при повторных вызовах __init__
        if not self._initialized:
            self.url = 'https://analitika.woysa.club/images/panel/json/download/niches.php'
            Loader._initialized = True

    async def get_data(self, categories, skip=0, max_concurrent_requests=5):
        """
        Асинхронно получает данные с сайта по указанным категориям.
        Использует aiohttp для параллельных запросов.

        :param categories: Список ID категорий для загрузки.
        :param skip: Количество записей для пропуска (пагинация).
        :param max_concurrent_requests: Максимальное количество одновременных запросов.
        :return: Сырой JSON-ответ от сервера или None в случае ошибки.
        """
        semaphore = asyncio.Semaphore(max_concurrent_requests) # Ограничиваем количество одновременных запросов

        async def fetch_one_cat(session, cat_id):
            async with semaphore: # Ожидаем разрешения на выполнение запроса
                params = {
                    'skip': skip,
                    'price_min': 0,
                    'price_max': 1060225,
                    'up_vy_min': 0,
                    'up_vy_max': 108682515,
                    'up_vy_pr_min': 0,
                    'up_vy_pr_max': 2900,
                    'sum_min': 1000,
                    'sum_max': 82432725,
                    'feedbacks_min': 0,
                    'feedbacks_max': 32767,
                    'trend': 'false',
                    'sort': 'sum_sale',
                    'sort_dir': '-1',
                    'id_cat': cat_id
                }
                try:
                    async with session.get(self.url, params=params) as response:
                        response.raise_for_status()  # Проверяет, не было ли HTTP-ошибок
                        data = await response.json()
                        # Предположим, что данные приходят в виде списка
                        # и нужно объединить данные из всех категорий
                        if isinstance(data, list):
                            return data
                        else:
                            # Если структура данных другая, возможно, нужно адаптировать
                            print(f"Предупреждение: Неожиданная структура данных для категории {cat_id}.")
                            return [data] # Возвращаем как список из одного элемента
                except aiohttp.ClientError as e:
                    print(f"Ошибка при загрузке данных для категории {cat_id}: {e}")
                    return [] # Возвращаем пустой список в случае ошибки
                except ValueError: # json.decoder.JSONDecodeError наследуется от ValueError
                    print(f"Ошибка: Ответ для категории {cat_id} не в формате JSON.")
                    return [] # Возвращаем пустой список в случае ошибки

        async with aiohttp.ClientSession() as session:
            tasks = [fetch_one_cat(session, cat_id) for cat_id in categories]
            results = await asyncio.gather(*tasks) # Ждем завершения всех задач

        # Объединяем результаты из всех категорий
        all_data = []
        for result_list in results:
            all_data.extend(result_list)

        return all_data # Возвращаем объединенный список

    def transform_data(self, raw_data):
        """
        Преобразует сырой JSON-ответ в словарь.

        :param raw_data: Список словарей (или другой структуры), полученной от get_data.
        :return: Преобразованный словарь.
        """
        # Пример простого преобразования: создаем словарь, где ключ - ID записи (если есть),
        # а значение - вся остальная информация.
        # Структура raw_data зависит от API woysa.club, пример условный.
        transformed = {}
        if isinstance(raw_data, list):
            for item in raw_data: # --- ИСПРАВЛЕНО: raw_ -> raw_data ---
                if isinstance(item, dict):
                    # Предположим, что у каждой записи есть ключ 'id'
                    record_id = item.get('id') # Используем 'id' как ключ
                    if record_id is not None:
                        transformed[record_id] = item
                    else:
                        # Если 'id' нет, можно использовать индекс или сгенерировать ключ
                        # или просто пропустить/обработать иначе
                        print(f"Предупреждение: Запись без 'id': {item}. Пропущена.")
                else:
                    print(f"Предупреждение: Элемент не является словарем: {item}. Пропущен.")
        else:
            print(f"Предупреждение: Переданные данные не являются списком: {raw_data}.")
        return transformed

    async def process_categories_in_batches(self, all_categories, skip=0, batch_size=10, max_concurrent_requests=5):
        """
        Разделяет список категорий на пакеты и асинхронно обрабатывает каждый пакет.

        :param all_categories: Полный список ID категорий для обработки.
        :param skip: Количество записей для пропуска (пагинация).
        :param batch_size: Размер одного пакета.
        :param max_concurrent_requests: Максимальное количество одновременных запросов внутри пакета.
        :return: Общий список данных из всех пакетов.
        """
        # Разбиваем список категорий на пакеты
        batches = np.array_split(all_categories, max(1, len(all_categories) // batch_size + (1 if len(all_categories) % batch_size else 0)))

        all_data = []
        for i, batch in enumerate(batches):
            print(f"Обработка пакета {i + 1}/{len(batches)} (категории: {list(batch)})")
            batch_data = await self.get_data(batch, skip=skip, max_concurrent_requests=max_concurrent_requests)
            all_data.extend(batch_data)

        return all_data

# Пример использования (асинхронный)
async def main_async():
    print("--- Тестирование Loader (асинхронно) ---")
    loader = Loader()

    categories_to_load = [100, 10000, 101, 10001] # Пример ID категорий
    print(f"Пытаемся асинхронно загрузить данные для категорий: {categories_to_load}")

    raw_data = await loader.get_data(categories_to_load, skip=10, max_concurrent_requests=3) # Пример с лимитом
    print(f"Получено {len(raw_data) if raw_data else 0} записей до преобразования.")

    if raw_data:
        transformed_data = loader.transform_data(raw_data)
        print(f"Данные преобразованы в словарь с {len(transformed_data)} ключами.")
        # Выведем первые несколько ключей
        print("Первые несколько ключей в преобразованном словаре:", list(transformed_data.keys())[:5])
    else:
        print("Данные не были получены или пусты.")

    print("--- Тестирование Loader (асинхронно) завершено ---")

# Пример использования (пакетная обработка)
async def main_batch_processing():
    print("\n--- Тестирование пакетной обработки ---")
    loader = Loader()

    all_categories = [100, 10000, 101, 10001, 102, 10002, 103, 10003, 104, 10004] # Больше категорий для примера
    print(f"Полный список категорий: {all_categories}")

    raw_data_batched = await loader.process_categories_in_batches(all_categories, skip=5, batch_size=3, max_concurrent_requests=2)
    print(f"Получено {len(raw_data_batched) if raw_data_batched else 0} записей (пакетная обработка).")

    if raw_data_batched:
        transformed_data_batched = loader.transform_data(raw_data_batched)
        print(f"Пакетные данные преобразованы в словарь с {len(transformed_data_batched)} ключами.")
        # Выведем первые несколько ключей
        print("Первые несколько ключей в преобразованном словаре (пакетная обработка):", list(transformed_data_batched.keys())[:5])
    else:
        print("Пакетные данные не были получены или пусты.")

    print("--- Тестирование пакетной обработки завершено ---")

if __name__ == "__main__":
    # Запуск асинхронных функций
    asyncio.run(main_async())
    asyncio.run(main_batch_processing())