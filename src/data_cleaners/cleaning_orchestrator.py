from .missing_handler import MissingValuesHandler
from .duplicate_remover import DuplicateRemover
from core.logger import Logger


class CleaningOrchestrator:
    """Оркестратор для управления процессом очистки данных"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.cleaners = []
        self.cleaning_reports = []
        
        # Инициализация очистчиков из конфигурации
        self._initialize_cleaners()
    
    def _initialize_cleaners(self):
        """Инициализация очистчиков на основе конфигурации"""
        cleaning_config = self.config.get('cleaning', {})
        
        # Обработчик пропусков
        missing_strategy = cleaning_config.get('missing_strategy', 'median')
        missing_handler = MissingValuesHandler({
            'strategy': missing_strategy
        })
        self.cleaners.append(missing_handler)
        
        # Удалитель дубликатов
        duplicate_remover = DuplicateRemover(self.config)
        self.cleaners.append(duplicate_remover)
    
    def clean_all(self, df):
        """
        Запуск всех очистчиков
        
        Args:
            df (pd.DataFrame): DataFrame для очистки
        
        Returns:
            pd.DataFrame: Очищенные данные
        """
        self.logger.info(f"Запуск очистки данных ({len(self.cleaners)} очистчиков)")
        self.cleaning_reports = []
        
        if df is None or df.empty:
            self.logger.error("Нет данных для очистки")
            return df
        
        df_cleaned = df.copy()
        initial_rows = len(df_cleaned)
        initial_columns = len(df_cleaned.columns)
        
        for cleaner in self.cleaners:
            cleaner_name = cleaner.__class__.__name__
            self.logger.info(f"Запуск очистчика: {cleaner_name}")
            
            try:
                df_cleaned = cleaner.clean(df_cleaned)
                report = cleaner.get_report()
                self.cleaning_reports.append(report)
                
                if report['success']:
                    self.logger.info(f"Очистчик {cleaner_name} завершил успешно")
                else:
                    self.logger.warning(f"Очистчик {cleaner_name} завершил с ошибками")
                    
            except Exception as e:
                self.logger.error(f"Ошибка в очистчике {cleaner_name}: {e}")
        
        # Сводная статистика
        final_rows = len(df_cleaned)
        final_columns = len(df_cleaned.columns)
        rows_removed = initial_rows - final_rows
        
        summary = {
            'initial_rows': initial_rows,
            'final_rows': final_rows,
            'rows_removed': rows_removed,
            'initial_columns': initial_columns,
            'final_columns': final_columns,
            'cleaners_count': len(self.cleaners),
            'reports': self.cleaning_reports
        }
        
        self.logger.info(f"Очистка завершена. Удалено строк: {rows_removed}")
        return df_cleaned, summary
    
    def print_cleaning_summary(self):
        """Вывод сводки очистки в консоль"""
        if not self.cleaning_reports:
            print("Очистка не проводилась")
            return
        
        print("\n" + "="*60)
        print("СВОДКА ОЧИСТКИ ДАННЫХ")
        print("="*60)
        
        total_actions = 0
        total_rows_affected = 0
        
        for report in self.cleaning_reports:
            print(f"\n{report['cleaner_name']}:")
            
            if report['actions_taken']:
                for action in report['actions_taken']:
                    total_actions += 1
                    total_rows_affected += action['details'].get('rows_deleted', 0) or \
                                        action['details'].get('missing_count', 0)
                    
                    # Форматированный вывод действий
                    if action['action'] == 'delete_rows':
                        details = action['details']
                        print(f"  ✓ Удалено {details['rows_deleted']} строк с пропусками в колонке '{details['column']}'")
                    
                    elif action['action'] == 'fill_missing':
                        details = action['details']
                        print(f"  ✓ Заполнено {details['missing_count']} пропусков в колонке '{details['column']}' "
                            f"(значение: {details['fill_value']})")
                    
                    elif action['action'] == 'remove_duplicate_rows':
                        details = action['details']
                        print(f"  ✓ Удалено {details['rows_deleted']} дублирующихся строк")
            else:
                print(f"  ✓ Проблемы не найдены")
        
        print("\n" + "-"*60)
        print(f"ИТОГО: Выполнено {total_actions} действий, затронуто {total_rows_affected} строк")
        print("="*60)