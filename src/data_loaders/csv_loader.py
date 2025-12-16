import pandas as pd
import os
from .base_loader import BaseDataLoader
from core.exceptions import DataLoadError


class CSVLoader(BaseDataLoader):
    """Загрузчик данных из CSV файлов"""
    
    def load(self, file_path, **kwargs):
        """
        Загрузка данных из CSV файла
        
        Args:
            file_path (str): Путь к CSV файлу
            **kwargs: Дополнительные параметры для pd.read_csv()
        
        Returns:
            pd.DataFrame: Загруженные данные
        """
        try:
            self.logger.info(f"Загрузка CSV файла: {file_path}")
            
            # Проверка существования файла
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Файл не найден: {file_path}")
            
            # Параметры по умолчанию
            default_params = {
                'encoding': self.config.get('encoding', 'utf-8'),
                'delimiter': self.config.get('delimiter', ','),
                'low_memory': False
            }
            
            # Объединение параметров
            params = {**default_params, **kwargs}
            
            # Загрузка данных
            self.data = pd.read_csv(file_path, **params)
            
            # Валидация
            self.data = self.validate_data(self.data)
            
            self.logger.info(f"CSV файл успешно загружен: {len(self.data)} строк")
            return self.data
            
        except Exception as e:
            error_msg = f"Ошибка загрузки CSV файла {file_path}: {str(e)}"
            self.logger.error(error_msg)
            raise DataLoadError(error_msg)