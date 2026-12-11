FROM python:3.13-slim

WORKDIR /app

# Спершу лише залежності: цей шар кешується, поки requirements.txt не зміниться
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Потім код застосунку і початкові дані (тести в образ не потрапляють, див. .dockerignore)
COPY app/ ./app/
COPY data/ ./data/

# Запуск не від root; папка data/ має бути доступна на запис (каталог зберігається у файлі)
RUN useradd --create-home appuser && chown -R appuser /app/data
USER appuser

EXPOSE 8000
# один воркер, бо каталог товарів зберігається в одному json-файлі
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "app:create_app()"]
