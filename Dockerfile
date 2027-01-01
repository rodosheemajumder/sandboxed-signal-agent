FROM python:3.12-slim
WORKDIR /app
RUN pip install fastapi uvicorn
COPY app.py db.py ./
COPY static static
COPY demo.db .
ENV DB=demo.db
CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}