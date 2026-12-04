# bd-offer: offer service for the pitch pages (stdlib HTTP + reportlab); ffmpeg cuts the frames the Slop Hunt AI referee looks at. Fonts: DejaVu (Latin/Cyrillic) and WenQuanYi Zen Hei (Chinese).
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core fonts-wqy-zenhei ffmpeg && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd -u 10001 -r -s /usr/sbin/nologin offer
USER offer
ENV DATA=/data PORT=8790 PYTHONUNBUFFERED=1
EXPOSE 8790
CMD ["python", "-u", "/app/offer_service.py"]
