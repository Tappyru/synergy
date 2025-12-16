from .base_model import BaseMLModel
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor


class RegressionModel(BaseMLModel):
    """Модель регрессии"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.model_type = config.get('model_type', 'random_forest')
        self._initialize_model()
    
    def _initialize_model(self):
        """Инициализация модели регрессии"""
        if self.model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                n_jobs=-1
            )
        elif self.model_type == 'linear_regression':
            self.model = LinearRegression()
        elif self.model_type == 'decision_tree':
            self.model = DecisionTreeRegressor(random_state=42)
        else:
            self.logger.warning(f"Неизвестный тип модели: {self.model_type}. Используется RandomForest")
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        
        self.logger.info(f"Инициализирована модель регрессии: {self.model_type}")
    
    def train(self, X_train, y_train):
        """Обучение модели регрессии"""
        self.logger.info(f"Обучение модели {self.model_type}...")
        
        try:
            self.model.fit(X_train, y_train)
            
            # Важность признаков (если доступно)
            if hasattr(self.model, 'feature_importances_'):
                self.feature_importance = dict(zip(
                    X_train.columns,
                    self.model.feature_importances_
                ))
            
            self.logger.info("Модель обучена успешно")
            return self.model
            
        except Exception as e:
            self.logger.error(f"Ошибка обучения модели: {e}")
            return None
    
    def predict(self, X):
        """Предсказание модели регрессии"""
        if self.model is None:
            self.logger.error("Модель не обучена")
            return None
        
        try:
            predictions = self.model.predict(X)
            return predictions
        except Exception as e:
            self.logger.error(f"Ошибка предсказания: {e}")
            return None
    
    def evaluate(self, X_test, y_test):
        """Оценка модели на тестовых данных"""
        if self.model is None:
            self.logger.error("Модель не обучена")
            return None
        
        try:
            # Предсказания
            y_pred = self.predict(X_test)
            
            # Расчет метрик
            metrics = self.calculate_metrics(y_test, y_pred, problem_type='regression')
            
            # Вывод результатов
            self.print_metrics()
            
            # Важность признаков
            if self.feature_importance:
                print("\nВАЖНОСТЬ ПРИЗНАКОВ:")
                print("-" * 40)
                for feature, importance in sorted(
                    self.feature_importance.items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:10]:  # Топ-10 признаков
                    print(f"{feature}: {importance:.4f}")
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Ошибка оценки модели: {e}")
            return None
        