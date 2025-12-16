import pandas as pd
from .base_validator import BaseValidator


class DuplicateValidator(BaseValidator):
    """Валидатор для проверки дубликатов"""
    
    def validate(self, df, columns=None, **kwargs):
        """
        Проверка дубликатов в данных
        
        Args:
            df (pd.DataFrame): DataFrame для проверки
            columns (list): Список колонок для проверки дубликатов
            **kwargs: Дополнительные параметры
        
        Returns:
            dict: Отчет валидации
        """
        self.reset_report()
        self.logger.info("Проверка дубликатов...")
        
        if df is None or df.empty:
            self.add_issue('empty_data', 'DataFrame пустой или None')
            return self.get_report()
        
        # Определяем колонки для проверки
        if columns is None:
            columns = df.columns.tolist()
        
        try:
            # Проверка дубликатов по всем строкам
            duplicates = df[df.duplicated(keep='first')]
            
            if not duplicates.empty:
                self.add_issue(
                    'duplicate_rows',
                    f'Найдено {len(duplicates)} дублирующихся строк',
                    {
                        'duplicate_count': len(duplicates),
                        'duplicate_indices': duplicates.index.tolist()[:10],  # Первые 10
                        'total_duplicates': len(duplicates)
                    }
                )
                self.logger.warning(f"Найдено {len(duplicates)} дублирующихся строк")
            
            # Проверка дубликатов по указанным колонкам
            for column in columns:
                if column in df.columns:
                    column_duplicates = df[column].duplicated().sum()
                    if column_duplicates > 0:
                        self.add_issue(
                            'duplicate_values',
                            f'В колонке "{column}" найдено {column_duplicates} дублирующихся значений',
                            {
                                'column': column,
                                'duplicate_count': column_duplicates
                            }
                        )
            
            if self.validation_report['passed']:
                self.logger.info("Дубликаты не найдены")
            else:
                self.logger.warning(f"Найдено проблем: {self.validation_report['issues_found']}")
            
            return self.get_report()
            
        except Exception as e:
            self.add_issue('validation_error', f'Ошибка при проверке дубликатов: {str(e)}')
            self.logger.error(f"Ошибка валидации дубликатов: {e}")
            return self.get_report()