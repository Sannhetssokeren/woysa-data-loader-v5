from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Создаем базовый класс для моделей
Base = declarative_base()

class DatabaseConnection:
    """
    Класс для подключения к базе данных и создания сессии.
    """
    def __init__(self, connection_string: str):
        """
        Инициализирует подключение к базе данных.

        :param connection_string: Строка подключения к БД (например, 'sqlite:///mydb.db', 'postgresql://user:pass@localhost/dbname').
        """
        self.engine = create_engine(connection_string)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    def get_session(self):
        """
        Возвращает новую сессию для работы с БД.
        """
        return self.SessionLocal()

    def create_tables(self):
        """
        Создает таблицы в БД на основе моделей, наследующихся от Base.
        """
        Base.metadata.create_all(bind=self.engine)

# Пример строки подключения (SQLite в памяти для тестирования)
# DATABASE_URL = "sqlite:///:memory:"

# Пример строки подключения (SQLite файл)
# DATABASE_URL = "sqlite:///shop.db"

# Пример строки подключения (PostgreSQL)
# DATABASE_URL = "postgresql://user:password@localhost/dbname"

# db_conn = DatabaseConnection(DATABASE_URL)