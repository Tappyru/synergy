from .statistics import StatisticsAnalyzer
from .ml_models.regression import RegressionModel
from core.logger import Logger


class AnalyzerOrchestrator:
    """Оркестратор для управления процессом анализа данных"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.analyzers = {}
        self.analysis_results = {}
        
        # Инициализация анализаторов
        self._initialize_analyzers()
    
    def _initialize_analyzers(self):
        """Инициализация анализаторов"""
        analysis_config = self.config.get('analysis', {})
        
        # Анализатор статистики
        if analysis_config.get('calculate_statistics', True):
            self.analyzers['statistics'] = StatisticsAnalyzer(self.config)
        
        # ML модель (если указан тип)
        ml_model_type = analysis_config.get('ml_model_type')
        if ml_model_type:
            self.analyzers['ml_model'] = RegressionModel({
                'model_type': ml_model_type
            })
    
    def analyze_all(self, df, target_column=None):
        """
        Запуск всех анализаторов
        
        Args:
            df (pd.DataFrame): DataFrame для анализа
            target_column (str): Целевая переменная для ML модели
        
        Returns:
            dict: Результаты анализа
        """
        self.logger.info(f"Запуск анализа данных ({len(self.analyzers)} анализаторов)")
        self.analysis_results = {}
        
        if df is None or df.empty:
            self.logger.error("Нет данных для анализа")
            return {}
        
        try:
            # 1. Базовая статистика
            if 'statistics' in self.analyzers:
                self.logger.info("Запуск анализа статистики...")
                stats = self.analyzers['statistics'].calculate_basic_stats(df)
                self.analysis_results['statistics'] = stats
                
                # Вывод отчета статистики
                stats_report = self.analyzers['statistics'].generate_stats_report(stats)
                print(stats_report)
            
            # 2. ML модель (если есть целевая переменная)
            if 'ml_model' in self.analyzers and target_column:
                self.logger.info(f"Запуск ML модели для целевой переменной: {target_column}")
                
                # Подготовка данных
                X_train, X_test, y_train, y_test = self.analyzers['ml_model'].prepare_data(
                    df, target_column,
                    test_size=self.config.get('analysis', {}).get('test_size', 0.2)
                )
                
                # Обучение модели
                model = self.analyzers['ml_model'].train(X_train, y_train)
                
                if model:
                    # Оценка модели
                    metrics = self.analyzers['ml_model'].evaluate(X_test, y_test)
                    self.analysis_results['ml_model'] = {
                        'model_type': self.analyzers['ml_model'].model_type,
                        'metrics': metrics,
                        'feature_importance': self.analyzers['ml_model'].feature_importance,
                        'train_size': len(X_train),
                        'test_size': len(X_test)
                    }
            
            self.logger.info("Анализ данных завершен")
            return self.analysis_results
            
        except Exception as e:
            self.logger.error(f"Ошибка анализа данных: {e}")
            return {}
    
    def print_analysis_summary(self):
        """Вывод сводки анализа"""
        if not self.analysis_results:
            print("Анализ не проводился")
            return
        
        print("\n" + "="*60)
        print("СВОДКА АНАЛИЗА ДАННЫХ")
        print("="*60)
        
        if 'statistics' in self.analysis_results:
            stats = self.analysis_results['statistics']
            print(f"\n📊 БАЗОВАЯ СТАТИСТИКА:")
            print(f"   Проанализировано колонок: {len(stats)}")
            
            # Суммарная информация
            total_rows = None
            if stats:
                first_col = list(stats.keys())[0]
                total_rows = stats[first_col].get('count', 'N/A')
                print(f"   Количество строк: {total_rows}")
        
        if 'ml_model' in self.analysis_results:
            ml_results = self.analysis_results['ml_model']
            print(f"\n🤖 ML МОДЕЛЬ ({ml_results['model_type']}):")
            print(f"   Размер обучающей выборки: {ml_results['train_size']}")
            print(f"   Размер тестовой выборки: {ml_results['test_size']}")
            
            if ml_results['metrics']:
                print(f"   Основная метрика (R² для регрессии): "
                    f"{ml_results['metrics'].get('r2', 'N/A'):.4f}")
        
        print("\n" + "="*60)