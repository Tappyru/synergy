import sys
import os

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

import sys
import io
import os

# Исправление кодировки для Windows CMD
if sys.platform == "win32":
    # Принудительно устанавливаем UTF-8 для вывода
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    
    # Альтернативный вариант: меняем кодовую страницу консоли
    os.system('chcp 65001 > nul')

from core.config import Config
from core.logger import Logger
from data_loaders import DataLoaderFactory

def main():
    """Основная функция запуска пайплайна"""
    print("=" * 50)
    print("Запуск Data Processing Pipeline")
    print("=" * 50)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="DataPipeline",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    logger.info("Пайплайн запущен")
    logger.info(f"Версия проекта: {config.get('project.version', 'не указана')}")
    
    # Тестирование загрузчиков
    test_data_loaders(logger, config)
    
    logger.info("Пайплайн завершен успешно")
    print("=" * 50)
    print("Пайплайн завершен")
    print("=" * 50)

def test_data_loaders(logger, config):
    """Тестирование загрузчиков данных"""
    logger.info("Тестирование загрузчиков данных...")
    
    # Создаем тестовые данные
    create_test_data()
    
    # Тестируем CSV загрузчик
    try:
        csv_loader = DataLoaderFactory.create_loader('csv')
        csv_path = os.path.join(config.get_path("paths.data_raw"), "test_data.csv")
        
        if os.path.exists(csv_path):
            data = csv_loader.load(csv_path)
            logger.info(f"CSV загрузчик: загружено {len(data)} строк")
        else:
            logger.warning(f"Тестовый файл не найден: {csv_path}")
            
    except Exception as e:
        logger.error(f"Ошибка CSV загрузчика: {e}")
    
    logger.info("Тестирование загрузчиков завершено")

def create_test_data():
    """Создание тестовых данных"""
    import pandas as pd
    import numpy as np
    
    # Создаем тестовый CSV файл
    data = {
        'id': range(1, 11),
        'name': [f'Product_{i}' for i in range(1, 11)],
        'price': np.random.uniform(10, 100, 10),
        'quantity': np.random.randint(1, 50, 10),
        'date': pd.date_range('2024-01-01', periods=10)
    }
    
    df = pd.DataFrame(data)
    
    # Сохраняем в data/raw
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/test_data.csv', index=False)
    df.to_excel('data/raw/test_data.xlsx', index=False)
    
    print("Тестовые данные созданы в data/raw/")

if __name__ == "__main__":
    main()
    
import sys
import os

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from data_loaders import DataLoaderFactory
from data_validators import ValidationOrchestrator

def main():
    """Основная функция запуска пайплайна"""
    print("=" * 50)
    print("Запуск Data Processing Pipeline")
    print("=" * 50)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="DataPipeline",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    logger.info("Пайплайн запущен")
    logger.info(f"Версия проекта: {config.get('project.version', 'не указана')}")
    
    # Тестирование загрузчиков
    data = test_data_loaders(logger, config)
    
    # Тестирование валидаторов (если данные загружены)
    if data is not None:
        test_data_validators(logger, config, data)
    
    logger.info("Пайплайн завершен успешно")
    print("=" * 50)
    print("Пайплайн завершен")
    print("=" * 50)

def test_data_loaders(logger, config):
    """Тестирование загрузчиков данных"""
    logger.info("Тестирование загрузчиков данных...")
    
    # Создаем тестовые данные
    create_test_data()
    
    # Тестируем CSV загрузчик
    try:
        csv_loader = DataLoaderFactory.create_loader('csv')
        csv_path = os.path.join(config.get_path("paths.data_raw"), "test_data.csv")
        
        if os.path.exists(csv_path):
            data = csv_loader.load(csv_path)
            logger.info(f"CSV загрузчик: загружено {len(data)} строк")
            return data
        else:
            logger.warning(f"Тестовый файл не найден: {csv_path}")
            
    except Exception as e:
        logger.error(f"Ошибка CSV загрузчика: {e}")
    
    logger.info("Тестирование загрузчиков завершено")
    return None

def test_data_validators(logger, config, data):
    """Тестирование валидаторов данных"""
    logger.info("Тестирование валидаторов данных...")
    
    try:
        # Создаем оркестратор валидации
        orchestrator = ValidationOrchestrator(config)
        
        # Запускаем валидацию
        validation_summary = orchestrator.validate_all(data)
        
        # Выводим сводку
        orchestrator.print_validation_summary()
        
        # Логируем результат
        if validation_summary['all_passed']:
            logger.info("Все проверки валидации пройдены")
        else:
            logger.warning(f"Найдено {validation_summary['total_issues']} проблем при валидации")
        
        return validation_summary
        
    except Exception as e:
        logger.error(f"Ошибка валидации данных: {e}")
        return None

def create_test_data():
    """Создание тестовых данных с проблемами для валидации"""
    import pandas as pd
    import numpy as np
    
    # Создаем тестовые данные с преднамеренными проблемами
    np.random.seed(42)
    
    data = {
        'id': list(range(1, 21)) + [20],  # Дубликат последней строки
        'name': [f'Product_{i}' for i in range(1, 22)],
        'price': list(np.random.uniform(10, 100, 20)) + [1000],  # Выброс в конце
        'quantity': list(np.random.randint(1, 50, 20)) + [None],  # Пропуск в конце
        'category': ['A', 'B', 'C'] * 7,
        'date': pd.date_range('2024-01-01', periods=21)
    }
    
    # Добавляем несколько пропусков
    data['price'][5] = None
    data['quantity'][10] = None
    
    df = pd.DataFrame(data)
    
    # Сохраняем в data/raw
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/test_data.csv', index=False)
    df.to_excel('data/raw/test_data.xlsx', index=False)
    
    print("Тестовые данные (с проблемами для валидации) созданы в data/raw/")

if __name__ == "__main__":
    main()
    
import sys
import os

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from data_loaders import DataLoaderFactory
from data_validators import ValidationOrchestrator
from data_cleaners import CleaningOrchestrator

def main():
    """Основная функция запуска пайплайна"""
    print("=" * 50)
    print("ЗАПУСК DATA PROCESSING PIPELINE")
    print("=" * 50)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="DataPipeline",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    logger.info("Пайплайн запущен")
    logger.info(f"Версия проекта: {config.get('project.version', 'не указана')}")
    
    # Шаг 1: Загрузка данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 1: ЗАГРУЗКА ДАННЫХ")
    logger.info("="*50)
    data = load_data(logger, config)
    
    if data is None:
        logger.error("Не удалось загрузить данные. Пайплайн остановлен.")
        return
    
    # Шаг 2: Валидация данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 2: ВАЛИДАЦИЯ ДАННЫХ")
    logger.info("="*50)
    validation_result = validate_data(logger, config, data)
    
    # Шаг 3: Очистка данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 3: ОЧИСТКА ДАННЫХ")
    logger.info("="*50)
    if data is not None:
        cleaned_data, cleaning_summary = clean_data(logger, config, data)
    
    logger.info("\n" + "="*50)
    logger.info("ПАЙПЛАЙН ЗАВЕРШЕН УСПЕШНО")
    logger.info("="*50)

def load_data(logger, config):
    """Загрузка данных"""
    logger.info("Загрузка данных...")
    
    # Создаем тестовые данные
    create_test_data()
    
    # Тестируем CSV загрузчик
    try:
        csv_loader = DataLoaderFactory.create_loader('csv')
        csv_path = os.path.join(config.get_path("paths.data_raw"), "test_data.csv")
        
        if os.path.exists(csv_path):
            data = csv_loader.load(csv_path)
            logger.info(f"✓ Данные загружены: {len(data)} строк, {len(data.columns)} колонок")
            return data
        else:
            logger.warning(f"Тестовый файл не найден: {csv_path}")
            return None
            
    except Exception as e:
        logger.error(f"✗ Ошибка загрузки данных: {e}")
        return None

def validate_data(logger, config, data):
    """Валидация данных"""
    logger.info("Валидация данных...")
    
    try:
        # Создаем оркестратор валидации
        orchestrator = ValidationOrchestrator(config)
        
        # Запускаем валидацию
        validation_summary = orchestrator.validate_all(data)
        
        # Выводим сводку
        orchestrator.print_validation_summary()
        
        # Логируем результат
        if validation_summary['all_passed']:
            logger.info("✓ Все проверки валидации пройдены")
        else:
            logger.warning(f"✗ Найдено {validation_summary['total_issues']} проблем при валидации")
        
        return validation_summary
        
    except Exception as e:
        logger.error(f"✗ Ошибка валидации данных: {e}")
        return None

def clean_data(logger, config, data):
    """Очистка данных"""
    logger.info("Очистка данных...")
    
    try:
        # Создаем оркестратор очистки
        orchestrator = CleaningOrchestrator(config)
        
        # Запускаем очистку
        cleaned_data, cleaning_summary = orchestrator.clean_all(data)
        
        # Выводим сводку
        orchestrator.print_cleaning_summary()
        
        # Логируем результат
        initial_rows = cleaning_summary['initial_rows']
        final_rows = cleaning_summary['final_rows']
        rows_removed = cleaning_summary['rows_removed']
        
        logger.info(f"✓ Очистка завершена")
        logger.info(f"  Исходно строк: {initial_rows}")
        logger.info(f"  После очистки: {final_rows}")
        logger.info(f"  Удалено строк: {rows_removed}")
        
        # Сохраняем очищенные данные
        save_cleaned_data(cleaned_data, config)
        
        return cleaned_data, cleaning_summary
        
    except Exception as e:
        logger.error(f"✗ Ошибка очистки данных: {e}")
        return data, None

def save_cleaned_data(data, config):
    """Сохранение очищенных данных"""
    try:
        output_path = config.get_path("paths.data_processed", "./data/processed")
        os.makedirs(output_path, exist_ok=True)
        
        file_path = os.path.join(output_path, "cleaned_data.csv")
        data.to_csv(file_path, index=False)
        print(f"\n✓ Очищенные данные сохранены: {file_path}")
        
    except Exception as e:
        print(f"\n✗ Ошибка сохранения данных: {e}")

def create_test_data():
    """Создание тестовых данных с проблемами для валидации"""
    import pandas as pd
    import numpy as np
    
    # Создаем тестовые данные с преднамеренными проблемами
    np.random.seed(42)
    
    data = {
        'id': list(range(1, 21)) + [20],  # Дубликат последней строки
        'name': [f'Product_{i}' for i in range(1, 22)],
        'price': list(np.random.uniform(10, 100, 20)) + [1000],  # Выброс в конце
        'quantity': list(np.random.randint(1, 50, 20)) + [None],  # Пропуск в конце
        'category': ['A', 'B', 'C'] * 7,
        'date': pd.date_range('2024-01-01', periods=21)
    }
    
    # Добавляем несколько пропусков
    data['price'][5] = None
    data['quantity'][10] = None
    
    df = pd.DataFrame(data)
    
    # Сохраняем в data/raw
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/test_data.csv', index=False)
    
    print("✓ Тестовые данные созданы в data/raw/test_data.csv")

if __name__ == "__main__":
    main()
    
import sys
import os

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from data_loaders import DataLoaderFactory
from data_validators import ValidationOrchestrator
from data_cleaners import CleaningOrchestrator
from data_analyzers import AnalyzerOrchestrator

def main():
    """Основная функция запуска пайплайна"""
    print("=" * 60)
    print("🚀 ЗАПУСК DATA PROCESSING PIPELINE")
    print("=" * 60)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="DataPipeline",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    logger.info("Пайплайн запущен")
    logger.info(f"Версия проекта: {config.get('project.version', 'не указана')}")
    
    # Шаг 1: Загрузка данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 1: ЗАГРУЗКА ДАННЫХ")
    logger.info("="*50)
    data = load_data(logger, config)
    
    if data is None:
        logger.error("Не удалось загрузить данные. Пайплайн остановлен.")
        return
    
    # Шаг 2: Валидация данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 2: ВАЛИДАЦИЯ ДАННЫХ")
    logger.info("="*50)
    validation_result = validate_data(logger, config, data)
    
    # Шаг 3: Очистка данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 3: ОЧИСТКА ДАННЫХ")
    logger.info("="*50)
    if data is not None:
        cleaned_data, cleaning_summary = clean_data(logger, config, data)
    
    # Шаг 4: Анализ данных
    logger.info("\n" + "="*50)
    logger.info("ШАГ 4: АНАЛИЗ ДАННЫХ")
    logger.info("="*50)
    if cleaned_data is not None:
        # Выбираем числовую колонку для прогнозирования
        numeric_cols = cleaned_data.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) > 1:
            # Используем вторую числовую колонку как целевую (первая часто это ID)
            target_col = numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]
            analysis_results = analyze_data(logger, config, cleaned_data, target_col)
    
    logger.info("\n" + "="*50)
    logger.info("✅ ПАЙПЛАЙН ЗАВЕРШЕН УСПЕШНО")
    logger.info("="*50)
    
    # Сохранение финального отчета
    save_final_report(config, {
        'initial_data_shape': data.shape if data is not None else (0, 0),
        'cleaned_data_shape': cleaned_data.shape if cleaned_data is not None else (0, 0),
        'validation_issues': validation_result.get('total_issues', 0) if validation_result else 0,
        'analysis_performed': 'ml_model' in analysis_results if analysis_results else False
    })

def load_data(logger, config):
    """Загрузка данных"""
    logger.info("Загрузка данных...")
    
    # Создаем тестовые данные
    create_test_data()
    
    # Тестируем CSV загрузчик
    try:
        csv_loader = DataLoaderFactory.create_loader('csv')
        csv_path = os.path.join(config.get_path("paths.data_raw"), "test_data.csv")
        
        if os.path.exists(csv_path):
            data = csv_loader.load(csv_path)
            logger.info(f"✅ Данные загружены: {len(data)} строк, {len(data.columns)} колонок")
            return data
        else:
            logger.warning(f"Тестовый файл не найден: {csv_path}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Ошибка загрузки данных: {e}")
        return None

def validate_data(logger, config, data):
    """Валидация данных"""
    logger.info("Валидация данных...")
    
    try:
        # Создаем оркестратор валидации
        orchestrator = ValidationOrchestrator(config)
        
        # Запускаем валидацию
        validation_summary = orchestrator.validate_all(data)
        
        # Выводим сводку
        orchestrator.print_validation_summary()
        
        # Логируем результат
        if validation_summary['all_passed']:
            logger.info("✅ Все проверки валидации пройдены")
        else:
            logger.warning(f"⚠️ Найдено {validation_summary['total_issues']} проблем при валидации")
        
        return validation_summary
        
    except Exception as e:
        logger.error(f"❌ Ошибка валидации данных: {e}")
        return None

def clean_data(logger, config, data):
    """Очистка данных"""
    logger.info("Очистка данных...")
    
    try:
        # Создаем оркестратор очистки
        orchestrator = CleaningOrchestrator(config)
        
        # Запускаем очистку
        cleaned_data, cleaning_summary = orchestrator.clean_all(data)
        
        # Выводим сводку
        orchestrator.print_cleaning_summary()
        
        # Логируем результат
        initial_rows = cleaning_summary['initial_rows']
        final_rows = cleaning_summary['final_rows']
        rows_removed = cleaning_summary['rows_removed']
        
        logger.info(f"✅ Очистка завершена")
        logger.info(f"  Исходно строк: {initial_rows}")
        logger.info(f"  После очистки: {final_rows}")
        logger.info(f"  Удалено строк: {rows_removed}")
        
        # Сохраняем очищенные данные
        save_cleaned_data(cleaned_data, config)
        
        return cleaned_data, cleaning_summary
        
    except Exception as e:
        logger.error(f"❌ Ошибка очистки данных: {e}")
        return data, None

def analyze_data(logger, config, data, target_column):
    """Анализ данных"""
    logger.info(f"Анализ данных, целевая переменная: {target_column}")
    
    try:
        # Создаем оркестратор анализа
        orchestrator = AnalyzerOrchestrator(config)
        
        # Запускаем анализ
        analysis_results = orchestrator.analyze_all(data, target_column)
        
        # Выводим сводку
        orchestrator.print_analysis_summary()
        
        logger.info("✅ Анализ данных завершен")
        return analysis_results
        
    except Exception as e:
        logger.error(f"❌ Ошибка анализа данных: {e}")
        return None

def save_cleaned_data(data, config):
    """Сохранение очищенных данных"""
    try:
        output_path = config.get_path("paths.data_processed", "./data/processed")
        os.makedirs(output_path, exist_ok=True)
        
        file_path = os.path.join(output_path, "cleaned_data.csv")
        data.to_csv(file_path, index=False)
        print(f"\n✅ Очищенные данные сохранены: {file_path}")
        
    except Exception as e:
        print(f"\n❌ Ошибка сохранения данных: {e}")

def save_final_report(config, summary):
    """Сохранение финального отчета"""
    try:
        reports_path = config.get_path("paths.reports", "./outputs/reports")
        os.makedirs(reports_path, exist_ok=True)
        
        report_file = os.path.join(reports_path, "pipeline_summary.txt")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("ОТЧЕТ О ВЫПОЛНЕНИИ DATA PIPELINE\n")
            f.write("=" * 60 + "\n\n")
            
            f.write("📊 СВОДКА РЕЗУЛЬТАТОВ:\n")
            f.write("-" * 40 + "\n")
            f.write(f"Исходные данные: {summary['initial_data_shape'][0]} строк, "
                f"{summary['initial_data_shape'][1]} колонок\n")
            f.write(f"Очищенные данные: {summary['cleaned_data_shape'][0]} строк, "
                f"{summary['cleaned_data_shape'][1]} колонок\n")
            f.write(f"Найдено проблем при валидации: {summary['validation_issues']}\n")
            f.write(f"ML анализ выполнен: {'Да' if summary['analysis_performed'] else 'Нет'}\n\n")
            
            f.write("✅ Пайплайн успешно завершен!\n")
            f.write("=" * 60 + "\n")
        
        print(f"\n📄 Финальный отчет сохранен: {report_file}")
        
    except Exception as e:
        print(f"\n❌ Ошибка сохранения отчета: {e}")

def create_test_data():
    """Создание тестовых данных с проблемами для валидации"""
    import pandas as pd
    import numpy as np
    
    # Создаем тестовые данные с преднамеренными проблемами
    np.random.seed(42)
    
    n_samples = 100
    data = {
        'id': list(range(1, n_samples + 1)),  # Преобразуем range в list
        'feature1': np.random.randn(n_samples) * 10 + 50,
        'feature2': np.random.randn(n_samples) * 5 + 30,
        'feature3': np.random.randn(n_samples) * 8 + 20,
        'target': np.random.randn(n_samples) * 15 + 100,  # Целевая переменная
        'category': np.random.choice(['A', 'B', 'C', 'D'], n_samples)
    }
    
    # Добавляем несколько пропусков
    indices_with_nulls = [5, 15, 25, 35]
    for i in indices_with_nulls:
        if i < len(data['feature1']):
            data['feature1'][i] = None
            data['feature2'][i] = None
    
    # Добавляем выбросы
    if 10 < len(data['feature3']):
        data['feature3'][10] = 150
    if 20 < len(data['target']):
        data['target'][20] = 250
    
    # Добавляем дубликаты - копируем последние 5 ID
    data['id'] = data['id'][:-5] + data['id'][-5:]  # Дублируем последние 5
    
    df = pd.DataFrame(data)
    
    # Сохраняем в data/raw
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/test_data.csv', index=False)
    
    print("✅ Тестовые данные для ML созданы в data/raw/test_data.csv")

if __name__ == "__main__":
    main()
    
import sys
import os

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from data_loaders import DataLoaderFactory
from data_validators import ValidationOrchestrator
from data_cleaners import CleaningOrchestrator
from data_analyzers import AnalyzerOrchestrator
from report_generators import ReportOrchestrator  # НОВЫЙ ИМПОРТ

def main():
    """Основная функция запуска пайплайна"""
    print("=" * 60)
    print("🚀 ЗАПУСК DATA PROCESSING PIPELINE")
    print("=" * 60)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="DataPipeline",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    logger.info("Пайплайн запущен")
    
    # Собираем результаты выполнения
    pipeline_results = {}
    
    # Шаг 1: Загрузка данных
    print("\n" + "="*50)
    print("ШАГ 1: ЗАГРУЗКА ДАННЫХ")
    print("="*50)
    data = load_data(logger, config)
    pipeline_results['load'] = {'success': data is not None}
    
    if data is None:
        print("❌ Не удалось загрузить данные. Пайплайн остановлен.")
        return
    
    # Шаг 2: Валидация данных
    print("\n" + "="*50)
    print("ШАГ 2: ВАЛИДАЦИЯ ДАННЫХ")
    print("="*50)
    validation_result = validate_data(logger, config, data)
    pipeline_results['validate'] = {'success': validation_result is not None}
    
    # Шаг 3: Очистка данных
    print("\n" + "="*50)
    print("ШАГ 3: ОЧИСТКА ДАННЫХ")
    print("="*50)
    cleaned_data, cleaning_summary = clean_data(logger, config, data)
    pipeline_results['clean'] = {'success': cleaned_data is not None}
    
    # Шаг 4: Анализ данных
    print("\n" + "="*50)
    print("ШАГ 4: АНАЛИЗ ДАННЫХ")
    print("="*50)
    if cleaned_data is not None:
        # Выбираем числовую колонку для прогнозирования
        numeric_cols = cleaned_data.select_dtypes(include=['number']).columns
        target_col = numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]
        
        analysis_results = analyze_data(logger, config, cleaned_data, target_col)
        pipeline_results['analyze'] = {'success': analysis_results is not None}
        
        # Добавляем результаты анализа
        if analysis_results:
            pipeline_results['analysis'] = analysis_results
    
    # Шаг 5: Генерация отчетов
    print("\n" + "="*50)
    print("ШАГ 5: ГЕНЕРАЦИЯ ОТЧЕТОВ")
    print("="*50)
    report_paths = generate_reports(logger, config, pipeline_results)
    pipeline_results['report'] = {'success': len(report_paths) > 0}
    
    # Итоговая сводка
    print_summary(pipeline_results)
    
    logger.info("Пайплайн завершен")

# ... (остальные функции остаются без изменений)

def generate_reports(logger, config, pipeline_results):
    """Генерация отчетов"""
    print("📊 Генерация отчетов...")
    
    try:
        # Создаем оркестратор отчетов
        orchestrator = ReportOrchestrator(config)
        
        # Проверяем, какие генераторы инициализировались
        print(f"Доступные генераторы: {list(orchestrator.generators.keys())}")
        
        # Генерируем отчеты
        report_paths = orchestrator.generate_all_reports(pipeline_results)
        
        # Выводим подробную информацию
        print(f"\nРезультат генерации отчетов:")
        for format_name, file_path in report_paths.items():
            if file_path and os.path.exists(file_path):
                print(f"  ✅ {format_name.upper()}: {file_path}")
            else:
                print(f"  ❌ {format_name.upper()}: Не создан")
        
        # Выводим сводку
        orchestrator.print_report_summary(report_paths)
        
        return report_paths
        
    except Exception as e:
        print(f"❌ Ошибка генерации отчетов: {e}")
        import traceback
        traceback.print_exc()
        return {}
    # В функции main(), перед вызовом generate_reports добавьте:
    print(f"\n📋 Данные для отчетов:")
    print(f"  load: {pipeline_results.get('load', {}).get('success', False)}")
    print(f"  validate: {pipeline_results.get('validate', {}).get('success', False)}")
    print(f"  clean: {pipeline_results.get('clean', {}).get('success', False)}")
    print(f"  analyze: {pipeline_results.get('analyze', {}).get('success', False)}")
    print(f"  Есть анализ: {'analysis' in pipeline_results}")
    if 'analysis' in pipeline_results:
        print(f"  Есть статистика: {'statistics' in pipeline_results['analysis']}")
        print(f"  Есть ML модель: {'ml_model' in pipeline_results['analysis']}")

def print_summary(results):
    """Вывод итоговой сводки"""
    print("\n" + "="*60)
    print("📋 ИТОГОВАЯ СВОДКА ВЫПОЛНЕНИЯ")
    print("="*60)
    
    steps = ['load', 'validate', 'clean', 'analyze', 'report']
    success_count = sum(1 for step in steps if results.get(step, {}).get('success', False))
    
    print(f"Всего шагов: {len(steps)}")
    print(f"Выполнено успешно: {success_count}")
    print(f"Процент успеха: {success_count/len(steps)*100:.1f}%")
    print()
    
    for step in steps:
        step_name = {
            'load': 'Загрузка данных',
            'validate': 'Валидация данных',
            'clean': 'Очистка данных',
            'analyze': 'Анализ данных',
            'report': 'Генерация отчетов'
        }.get(step, step)
        
        status = "✅ УСПЕХ" if results.get(step, {}).get('success', False) else "❌ ОШИБКА"
        print(f"{step_name}: {status}")
    
    print("\n" + "="*60)
    
    if success_count == len(steps):
        print("🎉 ВСЕ ШАГИ ВЫПОЛНЕНЫ УСПЕШНО!")
    else:
        print(f"⚠️ ВЫПОЛНЕНО {success_count}/{len(steps)} ШАГОВ")
    
    print("="*60)

if __name__ == "__main__":
    main()
    
#!/usr/bin/env python
"""
Скрипт для запуска планировщика пайплайна
"""

import sys
import os
import signal
import time

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from integration.scheduler import PipelineScheduler

def main():
    """Основная функция запуска планировщика"""
    print("=" * 60)
    print("🚀 ЗАПУСК ПЛАНИРОВЩИКА DATA PIPELINE")
    print("=" * 60)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="PipelineScheduler",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    # Создаем планировщик
    scheduler = PipelineScheduler(config)
    
    # Обработка сигналов для graceful shutdown
    def signal_handler(sig, frame):
        print("\n⏹️  Получен сигнал остановки...")
        scheduler.stop()
        print("✅ Планировщик остановлен")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Запускаем планировщик
        scheduler.start()
        
        # Бесконечный цикл (до получения сигнала остановки)
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n⏹️  Остановка по запросу пользователя...")
        scheduler.stop()
        print("✅ Планировщик остановлен")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        scheduler.stop()
        sys.exit(1)

if __name__ == "__main__":
    main()
    
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Основной скрипт запуска Data Processing Pipeline
"""

import sys
import os
import io

# Настройка кодировки для Windows
if sys.platform == "win32":
    # Для Windows: устанавливаем UTF-8 кодировку
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from data_loaders import DataLoaderFactory
from data_validators import ValidationOrchestrator
from data_cleaners import CleaningOrchestrator
from data_analyzers import AnalyzerOrchestrator
from report_generators import ReportOrchestrator

def main():
    """Основная функция запуска пайплайна"""
    print("=" * 60)
    print("ЗАПУСК DATA PROCESSING PIPELINE")
    print("=" * 60)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="DataPipeline",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    logger.info("Пайплайн запущен")
    
    # Собираем результаты выполнения
    pipeline_results = {}
    
    # Шаг 1: Загрузка данных
    print("\n" + "="*50)
    print("ШАГ 1: ЗАГРУЗКА ДАННЫХ")
    print("="*50)
    data = load_data(logger, config)
    pipeline_results['load'] = {'success': data is not None}
    
    if data is None:
        print("ОШИБКА: Не удалось загрузить данные. Пайплайн остановлен.")
        return
    
    # Шаг 2: Валидация данных
    print("\n" + "="*50)
    print("ШАГ 2: ВАЛИДАЦИЯ ДАННЫХ")
    print("="*50)
    validation_result = validate_data(logger, config, data)
    pipeline_results['validate'] = {'success': validation_result is not None}
    
    # Шаг 3: Очистка данных
    print("\n" + "="*50)
    print("ШАГ 3: ОЧИСТКА ДАННЫХ")
    print("="*50)
    cleaned_data, cleaning_summary = clean_data(logger, config, data)
    pipeline_results['clean'] = {'success': cleaned_data is not None}
    
    # Шаг 4: Анализ данных
    print("\n" + "="*50)
    print("ШАГ 4: АНАЛИЗ ДАННЫХ")
    print("="*50)
    if cleaned_data is not None:
        # Выбираем числовую колонку для прогнозирования
        numeric_cols = cleaned_data.select_dtypes(include=['number']).columns
        target_col = numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]
        
        analysis_results = analyze_data(logger, config, cleaned_data, target_col)
        pipeline_results['analyze'] = {'success': analysis_results is not None}
        
        # Добавляем результаты анализа
        if analysis_results:
            pipeline_results['analysis'] = analysis_results
    
    # Шаг 5: Генерация отчетов
    print("\n" + "="*50)
    print("ШАГ 5: ГЕНЕРАЦИЯ ОТЧЕТОВ")
    print("="*50)
    report_paths = generate_reports(logger, config, pipeline_results)
    pipeline_results['report'] = {'success': len(report_paths) > 0}
    
    # Итоговая сводка
    print_summary(pipeline_results)
    
    logger.info("Пайплайн завершен")

