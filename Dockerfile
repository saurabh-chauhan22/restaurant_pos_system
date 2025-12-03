FROM python:3.12-slim

# System deps
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project
COPY src/ /app/

# Environment
ENV PYTHONUNBUFFERED=1

# Collect static at build time (optional, but good for deployment)
RUN python manage.py collectstatic --noinput || echo "collectstatic failed (OK in dev)"

EXPOSE 8000

CMD ["gunicorn", "restaurant_sys.wsgi:application", "--bind", "0.0.0.0:8000"]
