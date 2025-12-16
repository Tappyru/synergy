from .duplicate_validator import DuplicateValidator
from .missing_validator import MissingValuesValidator
from .outlier_validator import OutlierValidator
from core.logger import Logger


class ValidationOrchestrator:
    """Оркестратор для управления процессом валидации"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.validators = []
        self.validation_reports = []
        
        # Инициализация валидаторов из конфигурации
        self._initialize_validators()
    
    def _initialize_validators(self):
        """Инициализация валидаторов на основе конфигурации"""
        validation_config = self.config.get('validation', {})
        
        if validation_config.get('check_duplicates', True):
            self.validators.append(DuplicateValidator(self.config))
        
        if validation_config.get('check_missing', True):
            self.validators.append(MissingValuesValidator(self.config))
        
        if validation_config.get('outlier_method'):
            outlier_config = {
                'method': validation_config.get('outlier_method', 'iqr'),
                'threshold': validation_config.get('zscore_threshold', 3.0)
            }
            validator = OutlierValidator({**self.config, **outlier_config})
            self.validators.append(validator)
    
    def validate_all(self, df):
        """
        Запуск всех валидаторов
        
        Args:
            df (pd.DataFrame): DataFrame для валидации
        
        Returns:
            dict: Сводный отчет валидации
        """
        self.logger.info(f"Запуск валидации данных ({len(self.validators)} валидаторов)")
        self.validation_reports = []
        
        if df is None or df.empty:
            self.logger.error("Нет данных для валидации")
            return {'total_issues': 0, 'all_passed': False, 'reports': []}
        
        total_issues = 0
        all_passed = True
        
        for validator in self.validators:
            report = validator.validate(df)
            self.validation_reports.append(report)
            
            if not report['passed']:
                all_passed = False
                total_issues += report['issues_found']
            
            self.logger.info(f"Валидатор {validator.__class__.__name__}: "
                           f"{'Пройден' if report['passed'] else 'Не пройден'} "
                           f"({report['issues_found']} проблем)")
        
        summary = {
            'total_issues': total_issues,
            'all_passed': all_passed,
            'reports': self.validation_reports,
            'validators_count': len(self.validators),
            'rows_checked': len(df),
            'columns_checked': len(df.columns)
        }
        
        if all_passed:
            self.logger.info("Все проверки валидации пройдены успешно")
        else:
            self.logger.warning(f"Найдено {total_issues} проблем при валидации")
        
        return summary
    
    def get_detailed_report(self):
        """Получение детализированного отчета валидации"""
        detailed_report = {
            'summary': {
                'total_validators': len(self.validators),
                'total_reports': len(self.validation_reports),
                'total_issues': sum(r['issues_found'] for r in self.validation_reports)
            },
            'validators': []
        }
        
        for report in self.validation_reports:
            detailed_report['validators'].append({
                'name': report['validator_name'],
                'issues_found': report['issues_found'],
                'passed': report['passed'],
                'issues': report['issues_details']
            })
        
        return detailed_report
    
    def print_validation_summary(self):
        """Вывод сводки валидации в консоль"""
        if not self.validation_reports:
            print("Валидация не проводилась")
            return
        
        print("\n" + "="*60)
        print("СВОДКА ВАЛИДАЦИИ ДАННЫХ")
        print("="*60)
        
        total_issues = 0
        for report in self.validation_reports:
            status = "✓ ПРОЙДЕН" if report['passed'] else "✗ НЕ ПРОЙДЕН"
            print(f"{report['validator_name']}: {status} ({report['issues_found']} проблем)")
            total_issues += report['issues_found']
        
        print("-"*60)
        
        if total_issues == 0:
            print("✓ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ УСПЕШНО")
        else:
            print(f"✗ НАЙДЕНО ПРОБЛЕМ: {total_issues}")
            
            # Вывод деталей проблем
            print("\nДЕТАЛИ ПРОБЛЕМ:")
            for report in self.validation_reports:
                if report['issues_details']:
                    print(f"\n{report['validator_name']}:")
                    for issue in report['issues_details']:
                        print(f"  - {issue['message']}")
        
        print("="*60)