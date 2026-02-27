FROM python:3.10-slim

WORKDIR /app

# Install native dependencies for Pillow if necessary
RUN apt-get update && apt-get install -y libglib2.0-0 libsm6 libxext6 libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Ensure the settings file can be written to
RUN chmod 777 .

ENV PORT 8080
EXPOSE 8080

CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
