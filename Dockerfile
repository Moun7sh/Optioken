FROM python:3.13-slim
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY optioken optioken
COPY templates templates
COPY static static
RUN useradd --system optioken && mkdir /data && chown optioken /data
USER optioken
ENV DATABASE=/data/optioken.db
VOLUME /data
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
