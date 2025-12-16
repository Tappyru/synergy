import os
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER
from core.logger import Logger

class SimplePDFGenerator:
    """Упрощенный генератор PDF отчетов"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
    
    def generate_pipeline_report(self, pipeline_results, output_path):
        """
        Упрощенная генерация PDF отчета
        """
        self.logger.info(f"Генерация упрощенного PDF отчета: {output_path}")
        
        try:
            # Создаем PDF с SimpleDocTemplate (проще чем canvas)
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )
            
            styles = getSampleStyleSheet()
            story = []
            
            # Заголовок
            title_style = styles['Heading1']
            title_style.alignment = TA_CENTER
            story.append(Paragraph("ОТЧЕТ О ВЫПОЛНЕНИИ DATA PIPELINE", title_style))
            story.append(Spacer(1, 20))
            
            # Дата
            story.append(Paragraph(f"<b>Дата выполнения:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
            story.append(Spacer(1, 10))
            
            # Сводка выполнения
            story.append(Paragraph("<b>СВОДКА ВЫПОЛНЕНИЯ</b>", styles['Heading2']))
            
            steps = ['load', 'validate', 'clean', 'analyze']
            success_count = sum(1 for step in steps if pipeline_results.get(step, {}).get('success', False))
            
            summary_text = f"""
            Всего шагов: 4<br/>
            Выполнено успешно: {success_count}<br/>
            Процент успеха: {success_count/4*100:.1f}%<br/>
            Статус выполнения: {'✅ УСПЕШНО' if success_count == 4 else '⚠️ ЧАСТИЧНО УСПЕШНО'}
            """
            story.append(Paragraph(summary_text, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Детали шагов
            story.append(Paragraph("<b>ДЕТАЛИ ШАГОВ</b>", styles['Heading2']))
            
            step_names = {
                'load': 'Загрузка данных',
                'validate': 'Валидация данных',
                'clean': 'Очистка данных',
                'analyze': 'Анализ данных'
            }
            
            for step in steps:
                step_name = step_names.get(step, step)
                success = pipeline_results.get(step, {}).get('success', False)
                status = "✅ УСПЕХ" if success else "❌ ОШИБКА"
                story.append(Paragraph(f"{step_name}: {status}", styles['Normal']))
            
            story.append(Spacer(1, 20))
            
            # Заключение
            story.append(Paragraph("<b>ЗАКЛЮЧЕНИЕ</b>", styles['Heading2']))
            
            if success_count == 4:
                conclusion = "Все этапы пайплайна выполнены успешно. Система готова к работе."
            elif success_count >= 2:
                conclusion = "Большинство этапов выполнены успешно. Рекомендуется проверить конфигурацию."
            else:
                conclusion = "Выполнение пайплайна завершилось с ошибками. Требуется анализ проблем."
            
            story.append(Paragraph(conclusion, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Подпись
            story.append(Paragraph(f"Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
            story.append(Paragraph("Data Processing Pipeline v1.0", styles['Normal']))
            
            # Собираем документ
            doc.build(story)
            
            self.logger.info(f"Упрощенный PDF отчет создан: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Ошибка генерации упрощенного PDF: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None