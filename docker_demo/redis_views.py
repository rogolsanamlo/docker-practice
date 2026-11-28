import json
import time

from django.http import JsonResponse

from .redis_client import r


# ۱) شمارنده بازدید (INCR)
def visits(request):
    count = r.incr("page:visits")
    return JsonResponse({"visits": count})


# ۲) کش با TTL (الگوی Cache-Aside)
def slow_data(request):
    key = "cache:slow_data"
    cached = r.get(key)
    if cached:
        return JsonResponse({"source": "redis", "data": json.loads(cached)})

    time.sleep(3)  # شبیه‌سازی کوئری کند
    data = {"message": "این داده گران بود!", "time": time.time()}
    r.set(key, json.dumps(data), ex=30)  # ۳۰ ثانیه در کش بماند
    return JsonResponse({"source": "database", "data": data})


# ۳) Rate limiter: حداکثر ۵ درخواست در دقیقه برای هر IP
def limited(request):
    ip = request.META.get("REMOTE_ADDR", "unknown")
    key = f"ratelimit:{ip}"

    count = r.incr(key)
    if count == 1:
        r.expire(key, 60)

    if count > 5:
        return JsonResponse(
            {"error": "too many requests", "retry_after": r.ttl(key)},
            status=429,
        )
    return JsonResponse({"ok": True, "requests_used": count})


# ۴) Leaderboard با Sorted Set
def add_score(request):
    name = request.GET.get("name", "guest")
    points = int(request.GET.get("points", 10))
    new_score = r.zincrby("leaderboard", points, name)
    return JsonResponse({"name": name, "score": new_score})


def leaderboard(request):
    top = r.zrevrange("leaderboard", 0, 4, withscores=True)
    return JsonResponse({"top5": [{"name": n, "score": s} for n, s in top]})