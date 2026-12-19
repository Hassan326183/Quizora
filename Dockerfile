FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .

RUN mkdir -p /data && chown -R 10001:10001 /data

USER 10001

ENV DATABASE_URL=sqlite:////data/quizora.db
ENV HOME=/tmp

EXPOSE 5001

CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--chdir", "/app/src", "app:create_app()"]