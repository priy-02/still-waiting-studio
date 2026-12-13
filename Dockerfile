FROM python:3.12-slim
WORKDIR /srv/app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt && useradd --create-home studio && mkdir runtime && chown studio runtime
COPY app.py .
COPY seed/ seed/
COPY sql/ sql/
COPY web/ web/
USER studio
EXPOSE 8127
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8127/api/workspace',timeout=4).close()"
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8127"]
