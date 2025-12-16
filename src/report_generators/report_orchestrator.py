import os
from datetime import datetime
from .pdf_generator import PDFReportGenerator
from .excel_generator import ExcelReportGenerator
from core.logger import Logger


class ReportOrchestrator:
    """Оркестратор для управления генерацией отчетов"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.generators = {}
        
        # Инициализация генераторов отчетов
        self._initialize_generators()
    
    def _initialize_generators(self):
        """Инициализация генераторов отчетов с проверкой доступности"""
        reporting_config = self.config.get('reporting', {})
        formats = reporting_config.get('formats', ['pdf', 'excel'])
        
        # Пытаемся загрузить УПРОЩЕННЫЙ PDF генератор
        try:
            from .simple_pdf_generator import SimplePDFGenerator
            if 'pdf' in formats:
                self.generators['pdf'] = SimplePDFGenerator(self.config)
                self.logger.info("Упрощенный PDF генератор инициализирован")
        except ImportError as e:
            self.logger.warning(f"Не удалось инициализировать PDF генератор: {e}")
        
        # Пытаемся загрузить Excel генератор
        try:
            from .excel_generator import ExcelReportGenerator
            if 'excel' in formats:
                self.generators['excel'] = ExcelReportGenerator(self.config)
                self.logger.info("Excel генератор инициализирован")
        except ImportError as e:
            self.logger.warning(f"Модуль openpyxl не установлен. Excel отчеты недоступны.")
    
    def generate_all_reports(self, pipeline_results, base_output_path=None):
        """
        Генерация всех отчетов
        
        Args:
            pipeline_results (dict): Результаты выполнения пайплайна
            base_output_path (str): Базовый путь для сохранения отчетов
        
        Returns:
            dict: Пути к созданным отчетам
        """
        self.logger.info(f"Генерация отчетов ({len(self.generators)} форматов)")
        
        if base_output_path is None:
            base_output_path = self.config.get_path("paths.reports", "./outputs/reports")
        
        # Создаем директорию если её нет
        os.makedirs(base_output_path, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_paths = {}
        
        for format_name, generator in self.generators.items():
            try:
                # Формируем имя файла с правильными расширениями
                if format_name == 'excel':
                    filename = f"pipeline_report_{timestamp}.xlsx"
                elif format_name == 'pdf':
                    filename = f"pipeline_report_{timestamp}.pdf"
                else:
                    filename = f"pipeline_report_{timestamp}.{format_name}"
                
                output_path = os.path.join(base_output_path, filename)
                
                # Генерируем отчет
                if format_name == 'pdf':
                    file_path = generator.generate_pipeline_report(pipeline_results, output_path)
                elif format_name == 'excel':
                    file_path = generator.generate_pipeline_report(pipeline_results, output_path)
                else:
                    continue
                
                if file_path:
                    report_paths[format_name] = file_path
                    self.logger.info(f"Создан {format_name.upper()} отчет: {file_path}")
                    
            except Exception as e:
                self.logger.error(f"Ошибка генерации {format_name} отчета: {e}")
        
        return report_paths
    
    def print_report_summary(self, report_paths):
        """Вывод сводки о созданных отчетах"""
        if not report_paths:
            print("⚠️ Отчеты не созданы")
            return
        
        print("\n" + "="*60)
        print("📄 СВОДКА СОЗДАННЫХ ОТЧЕТОВ")
        print("="*60)
        
        for format_name, file_path in report_paths.items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path) / 1024  # в КБ
                print(f"{format_name.upper()}: {file_path}")
                print(f"  Размер: {file_size:.1f} КБ")
                print(f"  Статус: ✅ СОЗДАН")
            else:
                print(f"{format_name.upper()}: {file_path}")
                print(f"  Статус: ❌ ОШИБКА СОЗДАНИЯ")
        
        print("="*60)