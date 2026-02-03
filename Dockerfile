FROM python:3.9-slim

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

RUN apt-get update && apt-get install -y git libpq-dev gcc curl python3-dev

WORKDIR /app
COPY requirements.txt .

RUN python -m venv $VIRTUAL_ENV && \
    pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip uninstall -y py-genproto && \

COPY . .

CMD ["python3", "-m", "pytest"]