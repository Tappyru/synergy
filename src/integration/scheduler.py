import os
import sys
import schedule
import time
import threading
from datetime import datetime
from core.logger import Logger
from core.config import Config


class PipelineScheduler:
    """Планировщик для автоматического запуска пайплайна"""
    
    def __init__(self, config=None):
        self.config = config or Config()
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.schedule_config = self.config.get('scheduler', {})
        self.is_running = False
        self.thread = None
    
    def setup_schedule(self):
        """Настройка расписания"""
        cron_expression = self.schedule_config.get('cron_expression', '0 9 * * 1-5')
        
        # Парсим cron выражение: "минута час день месяц день_недели"
        parts = cron_expression.split()
        if len(parts) != 5:
            self.logger.warning(f"Некорректное cron выражение: {cron_expression}. Используется по умолчанию.")
            parts = ['0', '9', '*', '*', '1-5']
        
        minute, hour, day, month, day_of_week = parts
        
        # Настраиваем расписание
        if minute != '*':
            getattr(schedule.every(), self._get_day_part(day_of_week)).at(f"{hour.zfill(2)}:{minute.zfill(2)}").do(self.run_pipeline)
        else:
            getattr(schedule.every(), self._get_day_part(day_of_week)).at(f"{hour.zfill(2)}:00").do(self.run_pipeline)
        
        self.logger.info(f"Расписание настроено: {cron_expression}")
    
    def _get_day_part(self, day_of_week):
        """Преобразование дня недели для schedule"""
        if day_of_week == '*':
            return 'day'
        elif '-' in day_of_week:  # Диапазон дней
            return 'monday'  # Будем запускать каждый день в диапазоне
        elif day_of_week.isdigit():
            days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
            day_index = int(day_of_week) - 1 if int(day_of_week) > 0 else 6
            return days[day_index]
        return 'day'
    
    def run_pipeline(self):
        """Запуск пайплайна"""
        self.logger.info(f"Автоматический запуск пайплайна: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Импортируем здесь чтобы избежать циклических импортов
            import subprocess
            import sys
            
            # Запускаем пайплайн в отдельном процессе
            script_path = os.path.join(os.path.dirname(__file__), '..', '..', 'scripts', 'run_pipeline.py')
            
            result = subprocess.run(
                [sys.executable, script_path],
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            
            if result.returncode == 0:
                self.logger.info("Пайплайн выполнен успешно")
                return True
            else:
                self.logger.error(f"Ошибка выполнения пайплайна:\n{result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Ошибка запуска пайплайна: {e}")
            return False
    
    def start(self):
        """Запуск планировщика"""
        if self.is_running:
            self.logger.warning("Планировщик уже запущен")
            return
        
        self.is_running = True
        self.setup_schedule()
        
        self.logger.info("Запуск планировщика...")
        
        # Запускаем в отдельном потоке
        self.thread = threading.Thread(target=self._run_scheduler)
        self.thread.daemon = True
        self.thread.start()
        
        self.logger.info("Планировщик запущен. Для остановки нажмите Ctrl+C")
    
    def _run_scheduler(self):
        """Основной цикл планировщика"""
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)  # Проверяем каждую минуту
    
    def stop(self):
        """Остановка планировщика"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        self.logger.info("Планировщик остановлен")
    
    def run_once_now(self):
        """Однократный запуск пайплайна сейчас"""
        self.logger.info("Ручной запуск пайплайна")
        return self.run_pipeline()