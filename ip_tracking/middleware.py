from .models import RequestLog, BlockedIP
from django.utils.timezone import now
from django.http import HttpResponseForbidden
from django.core.cache import cache
from django.utils.deprecation import MiddlewareMixin

class IPLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        ip = self.get_client_ip(request)

        if BlockedIP.objects.filter(ip_address=ip).exists():
            return HttpResponseForbidden("Your IP is blocked.")

        # Add geolocation from the middleware
        geo = getattr(request, 'geolocation', {})
        country = geo.get('country_name', '') if geo else ''
        city = geo.get('city', '') if geo else ''

        # Optionally cache geolocation for 24 hours
        cache_key = f'geo_{ip}'
        geo_data = cache.get(cache_key)
        if not geo_data:
            geo_data = {'country': country, 'city': city}
            cache.set(cache_key, geo_data, timeout=60 * 60 * 24)
        else:
            country = geo_data['country']
            city = geo_data['city']

        # Log the request with geolocation
        RequestLog.objects.create(
            ip_address=ip,
            path=request.path,
            timestamp=now(),
            country=country,
            city=city,
        )
        print(f"{ip} accessed {request.path} at {now()} from {city}, {country}")

    def get_client_ip(self, request):
        x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        return x_forwarded.split(",")[0].strip() if x_forwarded else request.META.get("REMOTE_ADDR", "0.0.0.0")

class IPTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = request.META.get("REMOTE_ADDR")
        path = request.path

        # Track all seen IPs
        tracked_ips = cache.get("tracked_ips", [])
        if ip not in tracked_ips:
            tracked_ips.append(ip)
            cache.set("tracked_ips", tracked_ips, timeout=3600)

        # Track request data per IP
        data = cache.get(ip, {"count": 0, "paths": []})
        data["count"] += 1
        data["paths"].append(path)
        cache.set(ip, data, timeout=3600)

        response = self.get_response(request)
        return response