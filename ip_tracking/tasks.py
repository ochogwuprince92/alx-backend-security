from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import SuspiciousIP
from django.core.cache import cache

# Sensitive paths to monitor
SENSITIVE_PATHS = ["/admin", "/login"]

@shared_task
def detect_anomalies():
    """
    Detects suspicious IP activity:
      - More than 100 requests/hour
      - Accessing sensitive paths (/admin, /login)
    """

    # Example: assuming we store request logs in cache (per IP per hour)
    one_hour_ago = timezone.now() - timedelta(hours=1)
    suspicious = []

    # Iterate over cached IPs (you may need a log model in real apps)
    all_ips = cache.get("tracked_ips", [])

    for ip in all_ips:
        request_data = cache.get(ip, {"count": 0, "paths": []})

        # Condition 1: Exceeded threshold
        if request_data["count"] > 100:
            suspicious.append((ip, f"Exceeded 100 requests in the last hour ({request_data['count']})"))

        # Condition 2: Accessed sensitive paths
        for path in request_data["paths"]:
            if any(path.startswith(sp) for sp in SENSITIVE_PATHS):
                suspicious.append((ip, f"Accessed sensitive path: {path}"))

    # Save flagged IPs into DB
    for ip, reason in suspicious:
        SuspiciousIP.objects.create(ip_address=ip, reason=reason)

    return f"Detected {len(suspicious)} suspicious IP(s)."
