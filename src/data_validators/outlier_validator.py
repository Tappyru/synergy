import pandas as pd
import numpy as np
from .base_validator import BaseValidator


class OutlierValidator(BaseValidator):
    """Валидатор для выявления выбросов"""
    
    def validate(self, df, method='iqr', threshold=1.5, columns=None, **kwargs):
        """
        Выявление выбросов в данных
        
        Args:
            df (pd.DataFrame): DataFrame для проверки
            method (str): Метод обнаружения ('iqr' или 'zscore')
            threshold (float): Порог для обнаружения выбросов
            columns (list): Список числовых колонок для проверки
            **kwargs: Дополнительные параметры
        
        Returns:
            dict: Отчет валидации
        """
        self.reset_report()
        self.logger.info(f"Поиск выбросов методом {method}...")
        
        if df is None or df.empty:
            self.add_issue('empty_data', 'DataFrame пустой или None')
            return self.get_report()
        
        # Определяем числовые колонки для проверки
        if columns is None:
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            columns = numeric_columns
        
        try:
            total_outliers = 0
            
            for column in columns:
                if column not in df.columns:
                    continue
                
                # Пропускаем нечисловые колонки
                if not pd.api.types.is_numeric_dtype(df[column]):
                    continue
                
                data = df[column].dropna()
                
                if len(data) < 3:  # Нужно минимум 3 точки для анализа
                    continue
                
                outliers = self._detect_outliers(data, method, threshold)
                
                if outliers.any():
                    outlier_count = outliers.sum()
                    total_outliers += outlier_count
                    outlier_percentage = (outlier_count / len(data)) * 100
                    
                    self.add_issue(
                        'outliers_detected',
                        f'Колонка "{column}": {outlier_count} выбросов ({outlier_percentage:.1f}%)',
                        {
                            'column': column,
                            'outlier_count': outlier_count,
                            'outlier_percentage': outlier_percentage,
                            'method': method,
                            'threshold': threshold,
                            'outlier_indices': df[outliers].index.tolist()[:20]  # Первые 20
                        }
                    )
            
            if total_outliers > 0:
                self.logger.warning(f"Найдено {total_outliers} выбросов")
            else:
                self.logger.info("Выбросы не найдены")
            
            return self.get_report()
            
        except Exception as e:
            self.add_issue('validation_error', f'Ошибка при поиске выбросов: {str(e)}')
            self.logger.error(f"Ошибка поиска выбросов: {e}")
            return self.get_report()
    
    def _detect_outliers(self, data, method, threshold):
        """Обнаружение выбросов различными методами"""
        if method.lower() == 'iqr':
            return self._iqr_method(data, threshold)
        elif method.lower() == 'zscore':
            return self._zscore_method(data, threshold)
        else:
            raise ValueError(f"Неизвестный метод: {method}")
    
    def _iqr_method(self, data, threshold=1.5):
        """Метод межквартильного размаха (IQR)"""
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        
        return (data < lower_bound) | (data > upper_bound)
    
    def _zscore_method(self, data, threshold=3.0):
        """Метод Z-score"""
        mean = data.mean()
        std = data.std()
        
        if std == 0:  # Если все значения одинаковые
            return pd.Series([False] * len(data), index=data.index)
        
        z_scores = np.abs((data - mean) / std)
        return z_scores > threshold
    