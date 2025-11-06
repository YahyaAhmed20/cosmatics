# Start Docker Kernel To Python
FROM python:3.11-slim-bullseye

# Show Python logs immediately
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    PORT=8080

# تثبيت الأدوات المطلوبة للباكيجات C و psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    build-essential \
    libpq-dev \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# نسخ ملفات الـ dependencies أولاً لتسريع build إذا ما اتغيروش
COPY requirements.txt /app/requirements.txt

# تثبيت الباكيجات
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r /app/requirements.txt

# نسخ باقي ملفات المشروع
COPY . /app/

# Expose port
EXPOSE 8080

# Command لتشغيل Gunicorn
CMD ["gunicorn", "project.wsgi:application", "--bind", "0.0.0.0:8080", "--workers", "3"]
