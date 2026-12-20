FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app
RUN pip install --no-cache-dir paho-mqtt==2.1.0

COPY app/sensor_mqtt.py /app/sensor.py

RUN useradd --system --uid 10003 --home-dir /app nodesensor
USER nodesensor

CMD ["python", "-u", "/app/sensor.py"]
