from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from core.logger import Logger


class BaseMLModel(ABC):
    """Базовый абстрактный класс для ML моделей"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.model = None
        self.metrics = {}
        self.feature_importance = {}
    
    @abstractmethod
    def train(self, X, y):
        """Абстрактный метод обучения модели"""
        pass
    
    @abstractmethod
    def predict(self, X):
        """Абстрактный метод предсказания"""
        pass
    
    def prepare_data(self, df, target_column, test_size=0.2, random_state=42):
        """
        Подготовка данных для обучения
        
        Args:
            df (pd.DataFrame): Исходные данные
            target_column (str): Целевая переменная
            test_size (float): Размер тестовой выборки
            random_state (int): Seed для воспроизводимости
        
        Returns:
            tuple: X_train, X_test, y_train, y_test
        """
        self.logger.info(f"Подготовка данных, целевая переменная: {target_column}")
        
        if target_column not in df.columns:
            raise ValueError(f"Целевая колонка '{target_column}' не найдена в данных")
        
        # Разделение на признаки и целевую переменную
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Удаляем нечисловые колонки (упрощенный подход)
        X_numeric = X.select_dtypes(include=[np.number])
        
        # Разделение на train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X_numeric, y, test_size=test_size, random_state=random_state
        )
        
        self.logger.info(f"Данные подготовлены: train={len(X_train)}, test={len(X_test)}")
        return X_train, X_test, y_train, y_test
    
    def calculate_metrics(self, y_true, y_pred, problem_type='regression'):
        """
        Расчет метрик качества модели
        
        Args:
            y_true: Истинные значения
            y_pred: Предсказанные значения
            problem_type (str): Тип задачи ('regression' или 'classification')
        
        Returns:
            dict: Метрики качества
        """
        from sklearn import metrics
        
        self.metrics = {}
        
        if problem_type == 'regression':
            # Метрики регрессии
            self.metrics['mse'] = metrics.mean_squared_error(y_true, y_pred)
            self.metrics['rmse'] = np.sqrt(self.metrics['mse'])
            self.metrics['mae'] = metrics.mean_absolute_error(y_true, y_pred)
            self.metrics['r2'] = metrics.r2_score(y_true, y_pred)
            self.metrics['mape'] = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
            
        elif problem_type == 'classification':
            # Метрики классификации
            self.metrics['accuracy'] = metrics.accuracy_score(y_true, y_pred)
            self.metrics['precision'] = metrics.precision_score(y_true, y_pred, average='weighted')
            self.metrics['recall'] = metrics.recall_score(y_true, y_pred, average='weighted')
            self.metrics['f1'] = metrics.f1_score(y_true, y_pred, average='weighted')
            
            # ROC-AUC для бинарной классификации
            if len(set(y_true)) == 2:
                self.metrics['roc_auc'] = metrics.roc_auc_score(y_true, y_pred)
        
        return self.metrics
    
    def print_metrics(self):
        """Вывод метрик в консоль"""
        if not self.metrics:
            print("Метрики не рассчитаны")
            return
        
        print("\n" + "=" * 50)
        print("МЕТРИКИ КАЧЕСТВА МОДЕЛИ")
        print("=" * 50)
        
        for metric_name, metric_value in self.metrics.items():
            if isinstance(metric_value, float):
                print(f"{metric_name}: {metric_value:.4f}")
            else:
                print(f"{metric_name}: {metric_value}")
        
        print("=" * 50)