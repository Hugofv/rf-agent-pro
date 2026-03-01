from prometheus_client import Counter, Histogram, Summary

chat_requests_total = Counter(
    "chat_requests_total",
    "Total number of chat requests",
    ["action"]
)

chat_request_duration_seconds = Histogram(
    "chat_request_duration_seconds",
    "Latency of chat requests",
)