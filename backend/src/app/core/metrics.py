"""Prometheus instrumentation.

Exposes request counters and a latency histogram, plus an ASGI middleware that records
both for every HTTP request. ``/metrics`` (wired in ``main.py``) serves the scrape target.
"""

from __future__ import annotations

import time

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

REQUEST_COUNT = Counter(
    "aeroops_http_requests_total",
    "Total HTTP requests.",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "aeroops_http_request_duration_seconds",
    "HTTP request latency in seconds.",
    ["method", "path"],
)


class PrometheusMiddleware(BaseHTTPMiddleware):
    """Time each request and increment the Prometheus collectors."""

    async def dispatch(self, request: Request, call_next):
        # Use the route template (e.g. /api/v1/flights/{flight_id}) to avoid label explosion.
        start = time.perf_counter()
        response = await call_next(request)
        elapsed = time.perf_counter() - start

        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)

        REQUEST_LATENCY.labels(request.method, path).observe(elapsed)
        REQUEST_COUNT.labels(request.method, path, response.status_code).inc()
        return response


def metrics_endpoint() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
