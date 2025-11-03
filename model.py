from abc import ABC, abstractmethod

class Model(ABC):
    """
    Базовый абстрактный класс модели.
    Определяет интерфейс для получения и преобразования данных.
    """

    @abstractmethod
    def get_data(self, *args, **kwargs):
        """
        Абстрактный метод для получения данных.
        Должен быть реализован в наследнике.
        """
        pass

    @abstractmethod
    def transform_data(self, raw_data):
        """
        Абстрактный метод для преобразования данных.
        Должен быть реализован в наследнике.
        """
        pass