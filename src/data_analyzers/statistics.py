import pandas as pd
import numpy as np
from core.logger import Logger


class StatisticsAnalyzer:
    """Анализатор базовой статистики"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
    
    def calculate_basic_stats(self, df):
        """
        Расчет базовой статистики
        
        Args:
            df (pd.DataFrame): DataFrame для анализа
        
        Returns:
            dict: Статистика по всем числовым колонкам
        """
        self.logger.info("Расчет базовой статистики...")
        
        if df is None or df.empty:
            self.logger.warning("Нет данных для анализа")
            return {}
        
        stats = {}
        
        try:
            # Только числовые колонки
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            
            for col in numeric_cols:
                col_stats = {
                    'count': int(df[col].count()),
                    'mean': float(df[col].mean()),
                    'median': float(df[col].median()),
                    'std': float(df[col].std()),
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'q1': float(df[col].quantile(0.25)),
                    'q3': float(df[col].quantile(0.75)),
                    'iqr': float(df[col].quantile(0.75) - df[col].quantile(0.25)),
                    'skewness': float(df[col].skew()),
                    'kurtosis': float(df[col].kurtosis())
                }
                
                # Попытка найти моду (может быть несколько)
                mode_result = df[col].mode()
                if not mode_result.empty:
                    col_stats['mode'] = float(mode_result.iloc[0])
                else:
                    col_stats['mode'] = None
                
                # Процент пропусков
                missing_pct = (df[col].isnull().sum() / len(df)) * 100
                col_stats['missing_percentage'] = float(missing_pct)
                
                stats[col] = col_stats
            
            self.logger.info(f"Рассчитана статистика для {len(numeric_cols)} числовых колонок")
            return stats
            
        except Exception as e:
            self.logger.error(f"Ошибка расчета статистики: {e}")
            return {}
    
    def generate_stats_report(self, stats):
        """Генерация текстового отчета статистики"""
        if not stats:
            return "Нет статистики для отчета"
        
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("БАЗОВАЯ СТАТИСТИКА ДАННЫХ")
        report_lines.append("=" * 60)
        
        for col, col_stats in stats.items():
            report_lines.append(f"\nКолонка: {col}")
            report_lines.append("-" * 40)
            
            for stat_name, stat_value in col_stats.items():
                if stat_value is not None:
                    if isinstance(stat_value, float):
                        report_lines.append(f"  {stat_name}: {stat_value:.4f}")
                    else:
                        report_lines.append(f"  {stat_name}: {stat_value}")
        
        report_lines.append("\n" + "=" * 60)
        return "\n".join(report_lines)
    