"""
Примеры использования Data Processing Pipeline.

Этот файл демонстрирует основные возможности системы.
"""

import sys
import os
sys.path.append('src')

def example_data_loading():
    """Пример загрузки данных"""
    from data_loaders import CSVLoader, ExcelLoader, DataLoaderFactory
    
    print("1. Загрузка данных через CSVLoader:")
    csv_loader = CSVLoader()
    data = csv_loader.load('data/raw/test_data.csv')
    print(f"   Загружено строк: {len(data)}")
    
    print("\n2. Загрузка через фабрику:")
    loader = DataLoaderFactory.create_loader('csv')
    data = loader.load('data/raw/test_data.csv')
    print(f"   Загружено строк: {len(data)}")
    
    return data

def example_data_validation(data):
    """Пример валидации данных"""
    from data_validators import ValidationOrchestrator
    
    print("\n3. Валидация данных:")
    validator = ValidationOrchestrator()
    report = validator.validate_all(data)
    
    print(f"   Найдено проблем: {report['total_issues']}")
    validator.print_validation_summary()
    
    return report

def example_data_analysis(data):
    """Пример анализа данных"""
    from data_analyzers import AnalyzerOrchestrator
    
    print("\n4. Анализ данных:")
    analyzer = AnalyzerOrchestrator()
    
    # Анализируем первую числовую колонку
    numeric_cols = data.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        target_col = numeric_cols[0]
        results = analyzer.analyze_all(data, target_col)
        print(f"   Проанализирована колонка: {target_col}")
    
    return results

if __name__ == "__main__":
    print("=" * 60)
    print("ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ DATA PIPELINE")
    print("=" * 60)
    
    # Пример 1: Загрузка данных
    data = example_data_loading()
    
    # Пример 2: Валидация
    if data is not None:
        validation_report = example_data_validation(data)
    
    # Пример 3: Анализ
    if data is not None:
        analysis_results = example_data_analysis(data)
    
    print("\n" + "=" * 60)
    print("ПРИМЕРЫ ВЫПОЛНЕНЫ УСПЕШНО!")
    print("=" * 60)