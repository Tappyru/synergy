from .csv_loader import CSVLoader
from .excel_loader import ExcelLoader
from core.exceptions import DataLoadError


class DataLoaderFactory:
    """Фабрика для создания загрузчиков данных"""
    
    @staticmethod
    def create_loader(loader_type, config=None):
        """
        Создание загрузчика данных
        
        Args:
            loader_type (str): Тип загрузчика ('csv', 'excel', 'sql', 'api')
            config (dict): Конфигурация загрузчика
        
        Returns:
            BaseDataLoader: Экземпляр загрузчика
        
        Raises:
            DataLoadError: Если тип загрузчика не поддерживается
        """
        loaders = {
            'csv': CSVLoader,
            'excel': ExcelLoader,
            # 'sql': SQLLoader,  # Добавим позже
            # 'api': APILoader   # Добавим позже
        }
        
        loader_class = loaders.get(loader_type.lower())
        
        if not loader_class:
            raise DataLoadError(f"Неподдерживаемый тип загрузчика: {loader_type}")
        
        return loader_class(config)
    
    @staticmethod
    def get_available_loaders():
        """Получение списка доступных загрузчиков"""
        return ['csv', 'excel']  # Пока только CSV и Excel