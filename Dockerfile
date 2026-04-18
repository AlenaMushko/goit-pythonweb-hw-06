FROM python:3.12-slim

ENV APP_HOME=/hw06-app-container
ENV SERVER_PORT=3000

WORKDIR $APP_HOME

COPY pyproject.toml poetry.lock ./

RUN pip install --upgrade pip && \
    pip install --no-cache-dir poetry && \
    poetry config virtualenvs.create false && \
    poetry install --only main --no-interaction --no-ansi --no-root

COPY . .

EXPOSE $SERVER_PORT

ENTRYPOINT ["python", "main.py"]
