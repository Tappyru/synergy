import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from core.logger import Logger


class ExcelReportGenerator:
    """Генератор Excel отчетов"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
    
    def generate_pipeline_report(self, pipeline_results, output_path):
        """
        Генерация Excel отчета о выполнении пайплайна
        
        Args:
            pipeline_results (dict): Результаты выполнения пайплайна
            output_path (str): Путь для сохранения Excel файла
        
        Returns:
            str: Путь к созданному файлу
        """
        self.logger.info(f"Генерация Excel отчета: {output_path}")
        
        try:
            # Создаем рабочую книгу
            wb = Workbook()
            ws = wb.active
            ws.title = "Сводка пайплайна"
            
            # 1. Заголовок отчета
            self._add_report_header(ws)
            
            # 2. Метаданные
            self._add_metadata_section(ws, 5)
            
            # 3. Сводка выполнения
            self._add_execution_summary(ws, 10, pipeline_results)
            
            # 4. Детали шагов
            self._add_steps_details(ws, 18, pipeline_results)
            
            # 5. Статистика данных (отдельный лист)
            if 'analysis' in pipeline_results and 'statistics' in pipeline_results['analysis']:
                stats_sheet = wb.create_sheet("Статистика данных")
                self._add_data_statistics(stats_sheet, pipeline_results['analysis']['statistics'])
            
            # 6. ML модель (отдельный лист)
            if 'analysis' in pipeline_results and 'ml_model' in pipeline_results['analysis']:
                ml_sheet = wb.create_sheet("ML модель")
                self._add_ml_model_section(ml_sheet, pipeline_results['analysis']['ml_model'])
            
            # Авто-ширина колонок
            for sheet in wb.sheetnames:
                ws = wb[sheet]
                for column in ws.columns:
                    max_length = 0
                    column_letter = get_column_letter(column[0].column)
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    ws.column_dimensions[column_letter].width = adjusted_width
            
            # Сохраняем файл
            wb.save(output_path)
            
            self.logger.info(f"Excel отчет создан: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Ошибка генерации Excel отчета: {e}")
            return None
    
    def _add_report_header(self, ws):
        """Добавление заголовка отчета"""
        ws.merge_cells('A1:F1')
        title_cell = ws['A1']
        title_cell.value = "ОТЧЕТ О ВЫПОЛНЕНИИ DATA PIPELINE"
        title_cell.font = Font(size=16, bold=True, color="2E4053")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Подзаголовок
        ws.merge_cells('A2:F2')
        subtitle_cell = ws['A2']
        subtitle_cell.value = "Автоматизированная система обработки данных"
        subtitle_cell.font = Font(size=12, italic=True, color="5D6D7E")
        subtitle_cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Пустая строка
        ws.row_dimensions[3].height = 20
    
    def _add_metadata_section(self, ws, start_row):
        """Добавление секции с метаданными"""
        # Заголовок секции
        ws.merge_cells(f'A{start_row}:F{start_row}')
        title_cell = ws[f'A{start_row}']
        title_cell.value = "МЕТАДАННЫЕ"
        title_cell.font = Font(size=14, bold=True, color="2874A6")
        title_cell.fill = PatternFill(start_color="D6EAF8", end_color="D6EAF8", fill_type="solid")
        
        # Данные метаданных
        metadata = [
            ["Дата выполнения:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ["Версия пайплайна:", "1.0.0"],
            ["Сгенерировано системой:", "Data Processing Pipeline"]
        ]
        
        for i, (key, value) in enumerate(metadata, start=start_row + 1):
            ws[f'A{i}'] = key
            ws[f'B{i}'] = value
            
            ws[f'A{i}'].font = Font(bold=True)
        
        # Пустая строка после секции
        ws.row_dimensions[start_row + len(metadata) + 1].height = 15
    
    def _add_execution_summary(self, ws, start_row, results):
        """Добавление сводки выполнения"""
        # Заголовок секции
        ws.merge_cells(f'A{start_row}:F{start_row}')
        title_cell = ws[f'A{start_row}']
        title_cell.value = "СВОДКА ВЫПОЛНЕНИЯ"
        title_cell.font = Font(size=14, bold=True, color="2874A6")
        title_cell.fill = PatternFill(start_color="D6EAF8", end_color="D6EAF8", fill_type="solid")
        
        # Подсчет успешных шагов
        steps_completed = sum(1 for step in ['load', 'validate', 'clean', 'analyze'] 
                            if step in results and results[step].get('success', False))
        
        summary_data = [
            ["Всего шагов:", "4"],
            ["Выполнено успешно:", str(steps_completed)],
            ["Процент успеха:", f"{steps_completed/4*100:.1f}%"],
            ["Статус выполнения:", "✅ УСПЕШНО" if steps_completed == 4 else "⚠️ ЧАСТИЧНО УСПЕШНО"]
        ]
        
        # Цвет статуса
        status_color = "D5F5E3" if steps_completed == 4 else "FCF3CF"
        
        for i, (key, value) in enumerate(summary_data, start=start_row + 1):
            ws[f'A{i}'] = key
            ws[f'B{i}'] = value
            
            ws[f'A{i}'].font = Font(bold=True)
            
            if key == "Статус выполнения:":
                ws[f'B{i}'].fill = PatternFill(start_color=status_color, end_color=status_color, fill_type="solid")
                ws[f'B{i}'].font = Font(bold=True)
    
    def _add_steps_details(self, ws, start_row, results):
        """Добавление деталей по шагам"""
        # Заголовок секции
        ws.merge_cells(f'A{start_row}:F{start_row}')
        title_cell = ws[f'A{start_row}']
        title_cell.value = "ДЕТАЛИ ШАГОВ"
        title_cell.font = Font(size=14, bold=True, color="2874A6")
        title_cell.fill = PatternFill(start_color="D6EAF8", end_color="D6EAF8", fill_type="solid")
        
        # Заголовки таблицы
        headers = ["Шаг", "Статус", "Детали"]
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=start_row + 1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="3498DB", end_color="3498DB", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Данные шагов
        steps_data = [
            ["Загрузка данных", 
            "✅ Успех" if results.get('load', {}).get('success') else "❌ Ошибка",
            f"Данные загружены" if results.get('load', {}).get('success') else "Ошибка загрузки"],
            
            ["Валидация данных",
            "✅ Успех" if results.get('validate', {}).get('success') else "❌ Ошибка",
            f"Проверки выполнены" if results.get('validate', {}).get('success') else "Ошибка валидации"],
            
            ["Очистка данных",
            "✅ Успех" if results.get('clean', {}).get('success') else "❌ Ошибка",
            f"Данные очищены" if results.get('clean', {}).get('success') else "Ошибка очистки"],
            
            ["Анализ данных",
            "✅ Успех" if results.get('analyze', {}).get('success') else "❌ Ошибка",
            f"Анализ выполнен" if results.get('analyze', {}).get('success') else "Ошибка анализа"]
        ]
        
        for row_idx, step_data in enumerate(steps_data, start=start_row + 2):
            for col_idx, value in enumerate(step_data, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                
                # Границы
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                cell.border = thin_border
                
                # Цвет статуса
                if col_idx == 2:  # Колонка статуса
                    if "✅" in str(value):
                        cell.fill = PatternFill(start_color="D5F5E3", end_color="D5F5E3", fill_type="solid")
                    else:
                        cell.fill = PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid")
    
    def _add_data_statistics(self, ws, stats):
        """Добавление статистики данных на отдельный лист"""
        if not stats:
            ws['A1'] = "Статистика недоступна"
            return
        
        # Заголовок
        ws['A1'] = "СТАТИСТИКА ДАННЫХ"
        ws['A1'].font = Font(size=14, bold=True, color="27AE60")
        
        # Заголовки таблицы
        headers = ["Колонка", "Count", "Mean", "Std", "Min", "Max", "Missing %"]
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="A3E4D7", end_color="A3E4D7", fill_type="solid")
        
        # Данные
        for row_idx, (col_name, col_stats) in enumerate(stats.items(), start=4):
            ws.cell(row=row_idx, column=1, value=col_name)
            ws.cell(row=row_idx, column=2, value=col_stats.get('count'))
            ws.cell(row=row_idx, column=3, value=col_stats.get('mean', 0))
            ws.cell(row=row_idx, column=4, value=col_stats.get('std', 0))
            ws.cell(row=row_idx, column=5, value=col_stats.get('min', 0))
            ws.cell(row=row_idx, column=6, value=col_stats.get('max', 0))
            ws.cell(row=row_idx, column=7, value=col_stats.get('missing_percentage', 0))
    
    def _add_ml_model_section(self, ws, ml_results):
        """Добавление информации о ML модели"""
        if not ml_results:
            ws['A1'] = "ML модель не обучена"
            return
        
        # Заголовок
        ws['A1'] = "МАШИННОЕ ОБУЧЕНИЕ"
        ws['A1'].font = Font(size=14, bold=True, color="8E44AD")
        
        # Информация о модели
        ws['A3'] = "Тип модели:"
        ws['B3'] = ml_results.get('model_type', 'Неизвестно')
        ws['A3'].font = Font(bold=True)
        
        ws['A4'] = "Размер обучающей выборки:"
        ws['B4'] = ml_results.get('train_size', 'N/A')
        ws['A4'].font = Font(bold=True)
        
        ws['A5'] = "Размер тестовой выборки:"
        ws['B5'] = ml_results.get('test_size', 'N/A')
        ws['A5'].font = Font(bold=True)
        
        # Метрики
        if ml_results.get('metrics'):
            ws['A7'] = "Метрики качества модели:"
            ws['A7'].font = Font(bold=True, size=12)
            
            row = 8
            for metric_name, metric_value in ml_results['metrics'].items():
                ws.cell(row=row, column=1, value=f"  {metric_name}:")
                if isinstance(metric_value, float):
                    ws.cell(row=row, column=2, value=f"{metric_value:.4f}")
                else:
                    ws.cell(row=row, column=2, value=metric_value)
                row += 1