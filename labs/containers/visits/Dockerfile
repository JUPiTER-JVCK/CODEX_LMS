FROM python:3.13-slim
RUN useradd --system --uid 10001 app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY visits.py .
USER 10001
CMD ["python", "visits.py"]
