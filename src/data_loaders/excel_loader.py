import pandas as pd
import os
from .base_loader import BaseDataLoader
from core.exceptions import DataLoadError


class ExcelLoader(BaseDataLoader):
    """Загрузчик данных из Excel файлов"""
    
    def load(self, file_path, **kwargs):
        """
        Загрузка данных из Excel файла
        
        Args:
            file_path (str): Путь к Excel файлу
            **kwargs: Дополнительные параметры для pd.read_excel()
        
        Returns:
            pd.DataFrame: Загруженные данные
        """
        try:
            self.logger.info(f"Загрузка Excel файла: {file_path}")
            
            # Проверка существования файла
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Файл не найден: {file_path}")
            
            # Параметры по умолчанию
            default_params = {
                'sheet_name': self.config.get('sheet_name', 0),
                'engine': 'openpyxl'
            }
            
            # Объединение параметров
            params = {**default_params, **kwargs}
            
            # Загрузка данных
            self.data = pd.read_excel(file_path, **params)
            
            # Валидация
            self.data = self.validate_data(self.data)
            
            self.logger.info(f"Excel файл успешно загружен: {len(self.data)} строк")
            return self.data
            
        except Exception as e:
            error_msg = f"Ошибка загрузки Excel файла {file_path}: {str(e)}"
            self.logger.error(error_msg)
            raise DataLoadError(error_msg)