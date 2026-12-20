FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY app/api.py app/generate_data.py app/siapkan_node.py app/backup_db.py ./

RUN useradd --system --uid 10001 --home-dir /app tani \
 && mkdir -p /data && chown tani:tani /data

USER tani
EXPOSE 5000

# Volume data kosong pada awal jalan: isi dulu dengan data dummy 12 node.
CMD ["sh", "-c", "[ -f /data/tani.db ] || python generate_data.py /data/tani.db; exec python api.py"]
