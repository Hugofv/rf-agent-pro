from fastapi import FastAPI

from packages.observability.logging import configure_logging
from packages.observability.tracing import configure_tracing, instrument_fastapi


async def lifespan(app: FastAPI):
    configure_logging()
    configure_tracing()
    # app.state.api =
    yield

app = FastAPI(title="Sales Chatbot Agent", version="0.1.0", lifespan=lifespan)
instrument_fastapi(app)

@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
