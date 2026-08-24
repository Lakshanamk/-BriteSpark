FROM python:3.11-slim
WORKDIR /app
RUN pip install fastapi uvicorn pydantic
COPY . .
EXPOSE 8082
CMD ["python", "main.py", "--port", "8082", "--failure-rate", "0.40"]
