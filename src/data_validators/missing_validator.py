import pandas as pd
import numpy as np
from .base_validator import BaseValidator


class MissingValuesValidator(BaseValidator):
    """Валидатор для проверки пропущенных значений"""
    
    def validate(self, df, threshold=0.5, **kwargs):
        """
        Проверка пропущенных значений в данных
        
        Args:
            df (pd.DataFrame): DataFrame для проверки
            threshold (float): Порог для критических пропусков (0-1)
            **kwargs: Дополнительные параметры
        
        Returns:
            dict: Отчет валидации
        """
        self.reset_report()
        self.logger.info("Проверка пропущенных значений...")
        
        if df is None or df.empty:
            self.add_issue('empty_data', 'DataFrame пустой или None')
            return self.get_report()
        
        try:
            # Общее количество пропусков
            total_missing = df.isnull().sum().sum()
            total_cells = df.size
            
            if total_missing > 0:
                missing_percentage = (total_missing / total_cells) * 100
                
                # Проверка по колонкам
                for column in df.columns:
                    column_missing = df[column].isnull().sum()
                    if column_missing > 0:
                        column_missing_pct = (column_missing / len(df)) * 100
                        
                        issue_type = 'warning'
                        if column_missing_pct > threshold * 100:
                            issue_type = 'critical'
                        
                        self.add_issue(
                            'missing_values',
                            f'Колонка "{column}": {column_missing} пропусков ({column_missing_pct:.1f}%)',
                            {
                                'column': column,
                                'missing_count': column_missing,
                                'missing_percentage': column_missing_pct,
                                'issue_type': issue_type,
                                'threshold': threshold
                            }
                        )
                
                self.logger.warning(f"Найдено {total_missing} пропущенных значений ({missing_percentage:.1f}%)")
            else:
                self.logger.info("Пропущенные значения не найдены")
            
            return self.get_report()
            
        except Exception as e:
            self.add_issue('validation_error', f'Ошибка при проверке пропусков: {str(e)}')
            self.logger.error(f"Ошибка валидации пропусков: {e}")
            return self.get_report()