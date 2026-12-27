FROM python:3.14-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY mathprep ./mathprep
COPY lessons ./lessons
COPY templates ./templates

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MATHPREP_DB=/tmp/mathprep.db
USER 10001:10001
EXPOSE 8080
# One process only: sessions are kept in its memory.
CMD ["python", "-m", "uvicorn", "mathprep.web:app", "--host", "0.0.0.0", "--port", "8080"]
