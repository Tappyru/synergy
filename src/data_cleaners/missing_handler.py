import pandas as pd
import numpy as np
from .base_cleaner import BaseCleaner


class MissingValuesHandler(BaseCleaner):
    """Обработчик пропущенных значений"""
    
    def clean(self, df, strategy='median', columns=None, **kwargs):
        """
        Обработка пропущенных значений
        
        Args:
            df (pd.DataFrame): DataFrame для очистки
            strategy (str): Стратегия обработки ('mean', 'median', 'mode', 'delete', 'constant')
            columns (list): Список колонок для обработки
            **kwargs: Дополнительные параметры
        
        Returns:
            pd.DataFrame: Очищенные данные
        """
        self.reset_report()
        self.logger.info(f"Обработка пропусков стратегией: {strategy}")
        
        if df is None or df.empty:
            self.logger.warning("Нет данных для очистки")
            return df
        
        df_cleaned = df.copy()
        
        # Определяем колонки для обработки
        if columns is None:
            # Все колонки с пропусками
            columns_with_missing = df.columns[df.isnull().any()].tolist()
            columns = columns_with_missing
        
        try:
            for column in columns:
                if column not in df.columns:
                    continue
                
                missing_count = df[column].isnull().sum()
                if missing_count == 0:
                    continue
                
                if strategy == 'delete':
                    # Удаление строк с пропусками
                    initial_rows = len(df_cleaned)
                    df_cleaned = df_cleaned.dropna(subset=[column])
                    rows_deleted = initial_rows - len(df_cleaned)
                    
                    self.add_action(
                        'delete_rows',
                        {
                            'column': column,
                            'rows_deleted': rows_deleted,
                            'missing_count': missing_count
                        }
                    )
                    self.update_affected(rows=rows_deleted, columns=[column])
                    
                    self.logger.info(f"Удалено {rows_deleted} строк с пропусками в колонке '{column}'")
                
                elif strategy in ['mean', 'median', 'mode']:
                    # Замена статистиками
                    fill_value = self._calculate_fill_value(df[column], strategy)
                    df_cleaned[column] = df_cleaned[column].fillna(fill_value)
                    
                    self.add_action(
                        'fill_missing',
                        {
                            'column': column,
                            'strategy': strategy,
                            'fill_value': float(fill_value) if pd.notna(fill_value) else None,
                            'missing_count': missing_count
                        }
                    )
                    self.update_affected(rows=missing_count, columns=[column])
                    
                    self.logger.info(f"Заполнено {missing_count} пропусков в колонке '{column}' значением {fill_value}")
                
                elif strategy == 'constant':
                    # Замена константой
                    constant_value = kwargs.get('constant_value', 0)
                    df_cleaned[column] = df_cleaned[column].fillna(constant_value)
                    
                    self.add_action(
                        'fill_constant',
                        {
                            'column': column,
                            'constant_value': constant_value,
                            'missing_count': missing_count
                        }
                    )
                    self.update_affected(rows=missing_count, columns=[column])
                    
                    self.logger.info(f"Заполнено {missing_count} пропусков в колонке '{column}' константой {constant_value}")
                
                else:
                    self.logger.warning(f"Неизвестная стратегия: {strategy}. Пропущена колонка {column}")
            
            if not self.cleaning_report['actions_taken']:
                self.logger.info("Пропущенные значения не найдены")
            
            return df_cleaned
            
        except Exception as e:
            self.cleaning_report['success'] = False
            self.logger.error(f"Ошибка обработки пропусков: {e}")
            return df
    
    def _calculate_fill_value(self, series, strategy):
        """Вычисление значения для заполнения"""
        if strategy == 'mean':
            return series.mean()
        elif strategy == 'median':
            return series.median()
        elif strategy == 'mode':
            mode_values = series.mode()
            return mode_values[0] if not mode_values.empty else None
        return None