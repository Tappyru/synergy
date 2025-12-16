#!/usr/bin/env python
"""
Скрипт для однократного запуска пайплайна с email отправкой
"""

import sys
import os

# Добавляем src в путь Python
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config import Config
from core.logger import Logger
from integration.email_sender import EmailSender
from integration.scheduler import PipelineScheduler

def main():
    """Однократный запуск пайплайна с отправкой отчетов"""
    print("=" * 60)
    print("🚀 ОДНОКРАТНЫЙ ЗАПУСК DATA PIPELINE")
    print("=" * 60)
    
    # Загрузка конфигурации
    config = Config()
    
    # Настройка логирования
    log_dir = config.get_path("paths.logs", "./outputs/logs")
    logger_setup = Logger(
        name="PipelineOnce",
        log_level=config.get("pipeline.log_level", "INFO"),
        log_dir=log_dir
    )
    logger = logger_setup.get_logger()
    
    print("1. Запуск пайплайна...")
    
    # Запускаем пайплайн
    scheduler = PipelineScheduler(config)
    success = scheduler.run_once_now()
    
    if not success:
        print("❌ Ошибка выполнения пайплайна")
        return
    
    print("✅ Пайплайн выполнен успешно")
    
    # Отправка email (если настроено)
    email_enabled = config.get('reporting.email_enabled', False)
    
    if email_enabled:
        print("\n2. Отправка отчетов по email...")
        
        # Ищем последние отчеты
        reports_dir = config.get_path("paths.reports", "./outputs/reports")
        
        if os.path.exists(reports_dir):
            # Получаем последние файлы отчетов
            import glob
            from datetime import datetime
            
            report_files = {}
            
            # Ищем файлы отчетов
            for ext in ['.pdf', '.xlsx', '.txt', '.json']:
                files = glob.glob(os.path.join(reports_dir, f"*{ext}"))
                if files:
                    # Берем самый новый файл
                    latest_file = max(files, key=os.path.getctime)
                    report_files[ext[1:]] = latest_file
            
            if report_files:
                # Отправляем email
                email_sender = EmailSender(config)
                
                subject = f"Data Pipeline Report {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                body = f"""Data Pipeline выполнен успешно.

Отчеты прикреплены к письму.

Дата выполнения: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
                
                email_sent = email_sender.send_report_email(
                    report_files,
                    subject=subject,
                    body=body
                )
                
                if email_sent:
                    print("✅ Email отправлен")
                else:
                    print("⚠️  Email не отправлен (проверьте настройки)")
            else:
                print("⚠️  Отчеты не найдены для отправки")
        else:
            print("⚠️  Папка с отчетами не найдена")
    
    print("\n" + "=" * 60)
    print("✅ ВЫПОЛНЕНИЕ ЗАВЕРШЕНО")
    print("=" * 60)

if __name__ == "__main__":
    main()