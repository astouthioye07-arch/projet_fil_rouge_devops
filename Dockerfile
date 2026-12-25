FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend backend
COPY frontend frontend
COPY database/schema.sql database/
RUN mkdir /data
ENV DB_PATH=/data/app.db
WORKDIR /app/backend
EXPOSE 5000
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0"]
