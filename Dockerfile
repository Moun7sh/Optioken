FROM python:3.12-slim
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py engine.py index.html controls.html *.js medium.css ./
ENV DATABASE=/data/pilot.db
VOLUME /data
CMD ["sh","-c","python -m uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
