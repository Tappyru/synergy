import pandas as pd
from abc import ABC, abstractmethod
from core.logger import Logger
from core.exceptions import DataLoadError


class BaseDataLoader(ABC):
    """Базовый абстрактный класс для загрузчиков данных"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.data = None
    
    @abstractmethod
    def load(self, **kwargs):
        """Абстрактный метод загрузки данных"""
        pass
    
    def validate_data(self, df):
        """Базовая валидация загруженных данных"""
        if df is None:
            raise DataLoadError("Данные не загружены")
        
        if df.empty:
            raise DataLoadError("Загружен пустой DataFrame")
        
        self.logger.info(f"Загружено {len(df)} строк, {len(df.columns)} столбцов")
        return df
    
    def get_data(self):
        """Получение загруженных данных"""
        if self.data is None:
            raise DataLoadError("Данные не загружены. Сначала вызовите метод load()")
        return self.data