import pandas as pd
from .base_cleaner import BaseCleaner


class DuplicateRemover(BaseCleaner):
    """Удалитель дубликатов"""
    
    def clean(self, df, columns=None, keep='first', **kwargs):
        """
        Удаление дубликатов
        
        Args:
            df (pd.DataFrame): DataFrame для очистки
            columns (list): Список колонок для проверки дубликатов
            keep (str): Какой дубликат оставить ('first', 'last', False)
            **kwargs: Дополнительные параметры
        
        Returns:
            pd.DataFrame: Очищенные данные
        """
        self.reset_report()
        self.logger.info("Удаление дубликатов...")
        
        if df is None or df.empty:
            self.logger.warning("Нет данных для очистки")
            return df
        
        df_cleaned = df.copy()
        initial_rows = len(df_cleaned)
        
        try:
            # Проверка дубликатов по всем строкам
            duplicates = df_cleaned[df_cleaned.duplicated(keep=keep)]
            duplicate_count = len(duplicates)
            
            if duplicate_count > 0:
                df_cleaned = df_cleaned.drop_duplicates(keep=keep)
                rows_deleted = initial_rows - len(df_cleaned)
                
                self.add_action(
                    'remove_duplicate_rows',
                    {
                        'duplicate_count': duplicate_count,
                        'rows_deleted': rows_deleted,
                        'keep_strategy': keep
                    }
                )
                self.update_affected(rows=rows_deleted)
                
                self.logger.info(f"Удалено {rows_deleted} дублирующихся строк")
            
            # Проверка дубликатов по отдельным колонкам
            if columns:
                for column in columns:
                    if column in df_cleaned.columns:
                        # Можно добавить логику обработки дубликатов в конкретных колонках
                        pass
            
            if not self.cleaning_report['actions_taken']:
                self.logger.info("Дубликаты не найдены")
            
            return df_cleaned
            
        except Exception as e:
            self.cleaning_report['success'] = False
            self.logger.error(f"Ошибка удаления дубликатов: {e}")
            return df