import logging
import os
import time
from logging.config import dictConfig

import psycopg
from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
dictConfig({
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"json": {"format": '{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}'}},
    "handlers": {"stdout": {"class": "logging.StreamHandler", "formatter": "json"}},
    "root": {"level": LOG_LEVEL, "handlers": ["stdout"]},
})
log = logging.getLogger("sample-api")
app = Flask(__name__)
metrics = PrometheusMetrics(app, group_by="endpoint")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://appuser:change-me@db:5432/appdb")

def db_connection():
    return psycopg.connect(DATABASE_URL, connect_timeout=3)

@app.get("/")
def index():
    return jsonify(service="sample-api", status="ok")

@app.get("/health/live")
def live():
    return jsonify(status="alive"), 200

@app.get("/health/ready")
def ready():
    try:
        with db_connection() as conn:
            conn.execute("SELECT 1")
        return jsonify(status="ready", database="connected"), 200
    except Exception:
        log.exception("Readiness check failed")
        return jsonify(status="not_ready", database="unavailable"), 503

@app.get("/api/message")
def message():
    with db_connection() as conn:
        row = conn.execute("SELECT message FROM app_messages ORDER BY id LIMIT 1").fetchone()
    return jsonify(message=row[0] if row else "Database is connected.")

@app.get("/api/time")
def current_time():
    return jsonify(unix_time=int(time.time()))

@app.errorhandler(Exception)
def handle_error(error):
    log.exception("Unhandled request error")
    return jsonify(error="internal_server_error"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
