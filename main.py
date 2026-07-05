from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
import time
import uuid

EMAIL = "22f3001101@ds.study.iitm.ac.in"

app = FastAPI()

# Startup time
START_TIME = time.time()

# In-memory log buffer
logs = deque(maxlen=1000)

# Prometheus counter
REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP requests"
)


@app.middleware("http")
async def metrics_and_logs(request: Request, call_next):
    REQUEST_COUNTER.inc()

    request_id = str(uuid.uuid4())
    ts = time.time()

    response = await call_next(request)

    logs.append({
        "level": "INFO",
        "ts": ts,
        "path": request.url.path,
        "request_id": request_id
    })

    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/work")
def work(n: int):
    # simulate K units of work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
def tail(limit: int = 10):
    return list(logs)[-limit:]