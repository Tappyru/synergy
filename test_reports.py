import sys
import os

# Добавляем src в путь Python
sys.path.append('src')

from core.config import Config
from report_generators import ReportOrchestrator

# Тестовые данные
test_results = {
    'load': {'success': True},
    'validate': {'success': True},
    'clean': {'success': True},
    'analyze': {'success': True},
    'analysis': {
        'statistics': {
            'feature1': {'count': 100, 'mean': 50.5, 'std': 10.2, 'min': 30.1, 'max': 70.3}
        },
        'ml_model': {
            'model_type': 'random_forest',
            'train_size': 80,
            'test_size': 20,
            'metrics': {'r2': 0.85, 'rmse': 5.2}
        }
    }
}

print("=" * 60)
print("ТЕСТИРОВАНИЕ ГЕНЕРАЦИИ ОТЧЕТОВ")
print("=" * 60)

config = Config()
orchestrator = ReportOrchestrator(config)

print(f"\nДоступные генераторы: {list(orchestrator.generators.keys())}")

report_paths = orchestrator.generate_all_reports(test_results)

print("\n" + "=" * 60)
print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
print("=" * 60)

if report_paths:
    for format_name, file_path in report_paths.items():
        if file_path and os.path.exists(file_path):
            file_size = os.path.getsize(file_path) / 1024  # в КБ
            print(f"✅ {format_name.upper()}: {file_path}")
            print(f"   Размер: {file_size:.1f} КБ")
        else:
            print(f"❌ {format_name.upper()}: Не создан")
else:
    print("❌ Отчеты не созданы")

print("\n" + "=" * 60)

# Проверим папку reports
print("\nСодержимое папки outputs/reports/:")
reports_dir = "outputs/reports"
if os.path.exists(reports_dir):
    files = os.listdir(reports_dir)
    if files:
        for file in files:
            file_path = os.path.join(reports_dir, file)
            file_size = os.path.getsize(file_path) / 1024
            print(f"  {file} ({file_size:.1f} KB)")
    else:
        print("  Папка пуста")
else:
    print("  Папка не существует")

print("=" * 60)