FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app
RUN pip install --no-cache-dir paho-mqtt==2.1.0

COPY app/logger_mqtt.py /app/logger.py

RUN useradd --system --uid 10002 --home-dir /app mqttlogger
USER mqttlogger

CMD ["python", "-u", "/app/logger.py"]
