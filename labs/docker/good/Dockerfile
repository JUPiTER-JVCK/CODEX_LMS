FROM python:3.13-slim
RUN useradd --system --uid 10001 app
WORKDIR /app
COPY app.py .
USER 10001
CMD ["python", "app.py"]
