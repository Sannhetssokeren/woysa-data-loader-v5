from sqlalchemy import Column, Integer
from database_config import Base

class AbstractBaseModel(Base):
    """
    Абстрактный базовый класс для всех моделей.
    Определяет общие поля (например, id) и конструктор.
    """
    # Сделаем этот класс абстрактным, чтобы он не создавал таблицу сам
    __abstract__ = True

    # Общее поле id для всех таблиц
    id = Column(Integer, primary_key=True, index=True)

    def __init__(self, **kwargs):
        """
        Конструктор, который заполняет все поля класса на основе переданных аргументов.
        """
        # Проходим по всем переданным аргументам
        for key, value in kwargs.items():
            # Проверяем, существует ли атрибут (колонка) с таким именем в классе
            if hasattr(self, key):
                # Устанавливаем значение атрибута
                setattr(self, key, value)
            else:
                # Можно игнорировать лишние аргументы или вызвать ошибку
                # raise ValueError(f"'{self.__class__.__name__}' has no attribute '{key}'")
                pass # Игнорируем атрибуты, не соответствующие колонкам модели

    def __repr__(self):
        """
        Базовое строковое представление объекта.
        """
        return f"<{self.__class__.__name__}(id={self.id})>"