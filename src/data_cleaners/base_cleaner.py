import pandas as pd
from abc import ABC, abstractmethod
from core.logger import Logger
from core.exceptions import DataCleaningError


class BaseCleaner(ABC):
    """Базовый абстрактный класс для очистчиков данных"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.cleaning_report = {
            'cleaner_name': self.__class__.__name__,
            'actions_taken': [],
            'rows_affected': 0,
            'columns_affected': [],
            'success': True
        }
    
    @abstractmethod
    def clean(self, df, **kwargs):
        """Абстрактный метод очистки данных"""
        pass
    
    def add_action(self, action, details=None):
        """Добавление действия в отчет очистки"""
        self.cleaning_report['actions_taken'].append({
            'action': action,
            'details': details or {}
        })
    
    def update_affected(self, rows=0, columns=None):
        """Обновление счетчиков затронутых данных"""
        self.cleaning_report['rows_affected'] += rows
        if columns:
            for col in columns:
                if col not in self.cleaning_report['columns_affected']:
                    self.cleaning_report['columns_affected'].append(col)
    
    def get_report(self):
        """Получение отчета очистки"""
        return self.cleaning_report
    
    def reset_report(self):
        """Сброс отчета очистки"""
        self.cleaning_report = {
            'cleaner_name': self.__class__.__name__,
            'actions_taken': [],
            'rows_affected': 0,
            'columns_affected': [],
            'success': True
        }