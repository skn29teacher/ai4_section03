FROM python:3.13-slim
LABEL ticket40.lesson="manual-v2"
WORKDIR /app
COPY booking.py .
RUN pip install --no-cache-dir "psycopg[binary]"
USER 10001:10001
EXPOSE 8000
CMD ["python", "-u", "booking.py"]
