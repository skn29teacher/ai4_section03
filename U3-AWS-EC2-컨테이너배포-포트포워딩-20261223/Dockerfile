FROM python:3.13-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 실습 전체의 버전 고정값을 사용하고 main.py에 필요한 패키지만 설치합니다.
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -c requirements.txt fastapi pydantic uvicorn

COPY main.py ./
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
