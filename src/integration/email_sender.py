import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from core.logger import Logger
from core.exceptions import DataPipelineError


class EmailSender:
    """Отправитель email с отчетами"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = Logger(name=self.__class__.__name__).get_logger()
        self.smtp_config = self._load_smtp_config()
    
    def _load_smtp_config(self):
        """Загрузка конфигурации SMTP"""
        email_config = self.config.get('email', {})
        
        return {
            'host': email_config.get('host', 'smtp.gmail.com'),
            'port': email_config.get('port', 587),
            'username': email_config.get('username', ''),
            'password': email_config.get('password', ''),
            'from_email': email_config.get('from_email', ''),
            'to_emails': email_config.get('to_emails', []),
            'use_tls': email_config.get('use_tls', True),
            'use_ssl': email_config.get('use_ssl', False)
        }
    
    def send_report_email(self, report_paths, subject=None, body=None):
        """
        Отправка отчетов по email
        
        Args:
            report_paths (dict): Словарь с путями к отчетам
            subject (str): Тема письма
            body (str): Текст письма
        
        Returns:
            bool: Успешность отправки
        """
        if not self.smtp_config['username'] or not self.smtp_config['password']:
            self.logger.warning("Конфигурация email не настроена. Отправка пропущена.")
            return False
        
        if not report_paths:
            self.logger.warning("Нет отчетов для отправки.")
            return False
        
        try:
            # Создаем сообщение
            msg = MIMEMultipart()
            
            # Заголовки
            msg['From'] = self.smtp_config['from_email']
            msg['To'] = ', '.join(self.smtp_config['to_emails'])
            msg['Subject'] = subject or f"Data Pipeline Report {datetime.now().strftime('%Y-%m-%d')}"
            
            # Текст письма
            email_body = body or self._create_default_email_body(report_paths)
            msg.attach(MIMEText(email_body, 'plain', 'utf-8'))
            
            # Прикрепляем файлы
            for format_name, file_path in report_paths.items():
                if file_path and os.path.exists(file_path):
                    self._attach_file(msg, file_path)
            
            # Отправка
            success = self._send_email(msg)
            
            if success:
                self.logger.info(f"Email с отчетами отправлен на {len(self.smtp_config['to_emails'])} адресов")
            else:
                self.logger.error("Ошибка отправки email")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Ошибка отправки email: {e}")
            return False
    
    def _create_default_email_body(self, report_paths):
        """Создание текста письма по умолчанию"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        body = f"""Data Processing Pipeline Report
================================
Дата выполнения: {timestamp}
================================

Созданные отчеты:
"""
        
        for format_name, file_path in report_paths.items():
            if file_path and os.path.exists(file_path):
                file_size = os.path.getsize(file_path) / 1024  # KB
                body += f"- {format_name.upper()}: {os.path.basename(file_path)} ({file_size:.1f} KB)\n"
        
        body += """
================================
Это автоматическое сообщение от Data Processing Pipeline.
Отчеты прикреплены к письму.
================================
"""
        return body
    
    def _attach_file(self, msg, file_path):
        """Прикрепление файла к email"""
        try:
            with open(file_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                
                filename = os.path.basename(file_path)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename="{filename}"'
                )
                
                msg.attach(part)
                self.logger.info(f"Файл прикреплен: {filename}")
                
        except Exception as e:
            self.logger.error(f"Ошибка прикрепления файла {file_path}: {e}")
    
    def _send_email(self, msg):
        """Отправка email через SMTP"""
        try:
            if self.smtp_config['use_ssl']:
                server = smtplib.SMTP_SSL(
                    self.smtp_config['host'],
                    self.smtp_config['port']
                )
            else:
                server = smtplib.SMTP(
                    self.smtp_config['host'],
                    self.smtp_config['port']
                )
            
            server.ehlo()
            
            if self.smtp_config['use_tls']:
                server.starttls()
                server.ehlo()
            
            server.login(
                self.smtp_config['username'],
                self.smtp_config['password']
            )
            
            server.send_message(msg)
            server.quit()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Ошибка SMTP соединения: {e}")
            return False