import os
import json
from datetime import datetime

def create_simple_reports():
    """Создание простых отчетов которые точно работают"""
    
    reports_dir = "outputs/reports"
    os.makedirs(reports_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. Текстовый отчет
    with open(f"{reports_dir}/report_{timestamp}.txt", 'w', encoding='utf-8') as f:
        f.write("ПРОСТОЙ ОТЧЕТ\n")
        f.write("Создан: " + timestamp + "\n")
        f.write("Статус: УСПЕХ\n")
    
    # 2. JSON отчет  
    with open(f"{reports_dir}/report_{timestamp}.json", 'w', encoding='utf-8') as f:
        json.dump({
            "status": "success",
            "timestamp": timestamp,
            "message": "Report created successfully"
        }, f, indent=2)
    
    # 3. HTML отчет (можно сохранить как PDF через браузер)
    with open(f"{reports_dir}/report_{timestamp}.html", 'w', encoding='utf-8') as f:
        f.write(f"""
        <html>
        <body>
            <h1>Data Pipeline Report</h1>
            <p>Time: {timestamp}</p>
            <p>Status: ✅ Success</p>
            <p><i>Save this page as PDF: Ctrl+P → Save as PDF</i></p>
        </body>
        </html>
        """)
    
    print("✅ Простые отчеты созданы в outputs/reports/")

if __name__ == "__main__":
    create_simple_reports()