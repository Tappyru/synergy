import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from datetime import datetime
from core.logger import Logger


class PDFReportGenerator:
    """Генератор PDF отчетов"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Настройка пользовательских стилей"""
        # Заголовок отчета
        self.styles.add(ParagraphStyle(
            name='CustomReportTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            alignment=TA_CENTER,
            spaceAfter=30,
            textColor=colors.HexColor('#2E4053')
        ))
        
        # Заголовок раздела
        self.styles.add(ParagraphStyle(
            name='CustomSectionTitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#2874A6')
        ))
        
        # Выделенный текст
        self.styles.add(ParagraphStyle(
            name='CustomHighlight',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#C0392B'),
            spaceAfter=6
        ))
    
    def generate_pipeline_report(self, pipeline_results, output_path):
        """
        Генерация отчета о выполнении пайплайна
        """
        self.logger.info(f"Генерация PDF отчета: {output_path}")
        
        try:
            # Создаем документ
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )
            
            story = []
            
            # 1. Заголовок отчета
            story.append(Paragraph("ОТЧЕТ О ВЫПОЛНЕНИИ DATA PIPELINE", self.styles['CustomReportTitle']))
            story.append(Spacer(1, 20))
            
            # 2. Метаданные
            metadata_elements = self._create_metadata_section()
            story.extend(metadata_elements)  # Используем extend вместо append
            story.append(Spacer(1, 20))
            
            # 3. Сводка выполнения
            summary_elements = self._create_execution_summary(pipeline_results)
            story.extend(summary_elements)  # Используем extend
            story.append(Spacer(1, 20))
            
            # 4. Детали по шагам
            steps_elements = self._create_steps_details(pipeline_results)
            story.extend(steps_elements)  # Используем extend
            story.append(Spacer(1, 20))
            
            # 5. Статистика данных
            if 'analysis' in pipeline_results and 'statistics' in pipeline_results['analysis']:
                stats_elements = self._create_data_statistics(pipeline_results['analysis']['statistics'])
                story.extend(stats_elements)  # Используем extend
                story.append(Spacer(1, 20))
            
            # 6. ML модель (если есть)
            if 'analysis' in pipeline_results and 'ml_model' in pipeline_results['analysis']:
                ml_elements = self._create_ml_model_section(pipeline_results['analysis']['ml_model'])
                story.extend(ml_elements)  # Используем extend
            
            # 7. Заключение
            conclusion_elements = self._create_conclusion(pipeline_results)
            story.extend(conclusion_elements)  # Используем extend
            
            # Собираем документ
            doc.build(story)
            
            self.logger.info(f"PDF отчет создан: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Ошибка генерации PDF отчета: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    def _create_metadata_section(self):
                """Создание секции с метаданными"""
                elements = []
                
                elements.append(Paragraph("МЕТАДАННЫЕ", self.styles['CustomSectionTitle']))
                
                metadata = [
                    ["Дата выполнения:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
                    ["Версия пайплайна:", "1.0.0"],
                    ["Сгенерировано системой:", "Data Processing Pipeline"]
                ]
        
                table = Table(metadata, colWidths=[2*inch, 3*inch])
                table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]))
        
                elements.append(table)
                return elements  # Возвращаем список элементов
    
    def _create_execution_summary(self, results):
        """Создание сводки выполнения"""
        elements = []
        
        elements.append(Paragraph("СВОДКА ВЫПОЛНЕНИЯ", self.styles['CustomSectionTitle']))
        
        # Подсчет успешных шагов
        steps_completed = sum(1 for step in ['load', 'validate', 'clean', 'analyze'] 
                            if step in results and results[step].get('success', False))
        
        summary_data = [
            ["Всего шагов:", "4"],
            ["Выполнено успешно:", str(steps_completed)],
            ["Процент успеха:", f"{steps_completed/4*100:.1f}%"],
            ["Статус выполнения:", "✅ УСПЕШНО" if steps_completed == 4 else "⚠️ ЧАСТИЧНО УСПЕШНО"]
        ]
        
        table = Table(summary_data, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, 3), (-1, 3), 
            colors.HexColor('#D5F5E3') if steps_completed == 4 else colors.HexColor('#FCF3CF'))
        ]))
        
        elements.append(table)
        return elements  # Возвращаем список элементов
    
    def _create_execution_summary(self, results):
        """Создание сводки выполнения"""
        elements = []
        
        elements.append(Paragraph("СВОДКА ВЫПОЛНЕНИЯ", self.styles['CustomSectionTitle']))
        
        # Подсчет успешных шагов
        steps_completed = sum(1 for step in ['load', 'validate', 'clean', 'analyze'] 
                            if step in results and results[step].get('success', False))
        
        summary_data = [
            ["Всего шагов:", "4"],
            ["Выполнено успешно:", str(steps_completed)],
            ["Процент успеха:", f"{steps_completed/4*100:.1f}%"],
            ["Статус выполнения:", "✅ УСПЕШНО" if steps_completed == 4 else "⚠️ ЧАСТИЧНО УСПЕШНО"]
        ]
        
        table = Table(summary_data, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, 3), (-1, 3), 
            colors.HexColor('#D5F5E3') if steps_completed == 4 else colors.HexColor('#FCF3CF'))
        ]))
        
        elements.append(table)
        return elements  # Возвращаем список элементов
    
    def _create_execution_summary(self, results):
        """Создание сводки выполнения"""
        elements = []
        
        elements.append(Paragraph("СВОДКА ВЫПОЛНЕНИЯ", self.styles['CustomSectionTitle']))
        
        # Подсчет успешных шагов
        steps_completed = sum(1 for step in ['load', 'validate', 'clean', 'analyze'] 
                            if step in results and results[step].get('success', False))
        
        summary_data = [
            ["Всего шагов:", "4"],
            ["Выполнено успешно:", str(steps_completed)],
            ["Процент успеха:", f"{steps_completed/4*100:.1f}%"],
            ["Статус выполнения:", "✅ УСПЕШНО" if steps_completed == 4 else "⚠️ ЧАСТИЧНО УСПЕШНО"]
        ]
        
        table = Table(summary_data, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, 3), (-1, 3), 
            colors.HexColor('#D5F5E3') if steps_completed == 4 else colors.HexColor('#FCF3CF'))
        ]))
        
        elements.append(table)
        return elements
    
    def _create_steps_details(self, results):
        """Создание деталей по шагам"""
        elements = []
        
        elements.append(Paragraph("ДЕТАЛИ ШАГОВ", self.styles['CustomSectionTitle']))
        
        steps_info = [
            ["Шаг", "Статус", "Детали"],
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
        
        table = Table(steps_info, colWidths=[1.5*inch, 1.5*inch, 2.5*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(table)
        return elements
    
    def _create_data_statistics(self, stats):
        """Создание секции статистики данных"""
        elements = []
        
        elements.append(Paragraph("СТАТИСТИКА ДАННЫХ", self.styles['CustomSectionTitle']))
        
        if not stats:
            elements.append(Paragraph("Статистика недоступна", self.styles['Normal']))
            return elements
        
        # Создаем таблицу с основной статистикой для первой колонки
        first_column = list(stats.keys())[0] if stats else None
        
        if first_column:
            col_stats = stats[first_column]
            
            stats_data = [
                ["Метрика", "Значение"],
                ["Количество", str(col_stats.get('count', 'N/A'))],
                ["Среднее", f"{col_stats.get('mean', 0):.2f}"],
                ["Медиана", f"{col_stats.get('median', 0):.2f}"],
                ["Стандартное отклонение", f"{col_stats.get('std', 0):.2f}"],
                ["Минимум", f"{col_stats.get('min', 0):.2f}"],
                ["Максимум", f"{col_stats.get('max', 0):.2f}"],
                ["Процент пропусков", f"{col_stats.get('missing_percentage', 0):.1f}%"]
            ]
            
            table = Table(stats_data, colWidths=[2.5*inch, 2*inch])
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27AE60')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 10))
            elements.append(Paragraph(f"<i>Статистика для колонки: '{first_column}'</i>", self.styles['Normal']))
        
        # Информация о всех колонках
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(f"Всего проанализировано колонок: {len(stats)}", self.styles['Normal']))
        
        return elements
    
    def _create_ml_model_section(self, ml_results):
        """Создание секции ML модели"""
        elements = []
        
        elements.append(Paragraph("МАШИННОЕ ОБУЧЕНИЕ", self.styles['CustomSectionTitle']))
        
        if not ml_results:
            elements.append(Paragraph("ML модель не обучена", self.styles['Normal']))
            return elements
        
        # Информация о модели
        model_info = [
            ["Тип модели:", ml_results.get('model_type', 'Неизвестно')],
            ["Размер обучающей выборки:", str(ml_results.get('train_size', 'N/A'))],
            ["Размер тестовой выборки:", str(ml_results.get('test_size', 'N/A'))],
        ]
        
        table = Table(model_info, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        
        # Метрики модели
        if ml_results.get('metrics'):
            elements.append(Spacer(1, 10))
            elements.append(Paragraph("Метрики качества модели:", self.styles['Normal']))
            
            metrics = ml_results['metrics']
            for metric_name, metric_value in metrics.items():
                if isinstance(metric_value, float):
                    elements.append(Paragraph(f"  • {metric_name}: {metric_value:.4f}", self.styles['Normal']))
        
        return elements
    
    def _create_conclusion(self, results):
        """Создание заключительной секции"""
        elements = []
        
        elements.append(Paragraph("ЗАКЛЮЧЕНИЕ", self.styles['CustomSectionTitle']))
        
        steps_completed = sum(1 for step in ['load', 'validate', 'clean', 'analyze'] 
                            if step in results and results[step].get('success', False))
        
        if steps_completed == 4:
            conclusion_text = """
            Все этапы пайплайна выполнены успешно. Данные были загружены, проверены, очищены и проанализированы.
            Система готова к работе с реальными данными. Рекомендуется регулярное выполнение пайплайна для 
            поддержания качества данных.
            """
        elif steps_completed >= 2:
            conclusion_text = """
            Большинство этапов пайплайна выполнены успешно. Имеются незначительные проблемы, требующие внимания.
            Рекомендуется проверить конфигурацию и входные данные.
            """
        else:
            conclusion_text = """
            Выполнение пайплайна завершилось с ошибками. Требуется детальный анализ проблем и корректировка
            конфигурации или входных данных.
            """
        
        elements.append(Paragraph(conclusion_text, self.styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Дата и подпись
        elements.append(Paragraph(f"Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M')}", 
                                self.styles['Normal']))
        elements.append(Paragraph("---", self.styles['Normal']))
        elements.append(Paragraph("Data Processing Pipeline v1.0", self.styles['Normal']))
        
        return elements