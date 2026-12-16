# Une image par microservice : docker build --build-arg SERVICE=AuthService -f deploy/common/Dockerfile .
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1
ARG SERVICE
WORKDIR /app

COPY ${SERVICE}/requirements.txt ${SERVICE}/requirements.txt
RUN pip install --no-cache-dir -r ${SERVICE}/requirements.txt

COPY ${SERVICE}/ ${SERVICE}/
COPY deploy/common/start_service.py deploy/common/

ENV SERVICE=${SERVICE}
CMD exec python deploy/common/start_service.py $SERVICE
