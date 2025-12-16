import pandas as pd
from abc import ABC, abstractmethod
from core.logger import Logger
from core.exceptions import DataValidationError


class BaseValidator(ABC):
    """Базовый абстрактный класс для валидаторов данных"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.validation_report = {
            'validator_name': self.__class__.__name__,
            'issues_found': 0,
            'issues_details': [],
            'passed': True
        }
    
    @abstractmethod
    def validate(self, df, **kwargs):
        """Абстрактный метод валидации данных"""
        pass
    
    def add_issue(self, issue_type, message, details=None):
        """Добавление проблемы в отчет валидации"""
        self.validation_report['issues_found'] += 1
        self.validation_report['issues_details'].append({
            'type': issue_type,
            'message': message,
            'details': details or {}
        })
        self.validation_report['passed'] = False
    
    def get_report(self):
        """Получение отчета валидации"""
        return self.validation_report
    
    def reset_report(self):
        """Сброс отчета валидации"""
        self.validation_report = {
            'validator_name': self.__class__.__name__,
            'issues_found': 0,
            'issues_details': [],
            'passed': True
        }