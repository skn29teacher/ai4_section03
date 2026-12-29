FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt && python -m pip check
COPY app.py healthcheck.py index.html ./
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=3s --timeout=3s --start-period=6s --retries=2 CMD ["python", "healthcheck.py"]
CMD ["python", "-u", "app.py"]
