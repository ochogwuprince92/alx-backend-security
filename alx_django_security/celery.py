from celery.schedules import crontab

app.conf.beat_schedule = {
    "detect-anomalies-every-hour": {
        "task": "ip_tracking.tasks.detect_anomalies",
        "schedule": crontab(minute=0, hour="*"),
    },
}
