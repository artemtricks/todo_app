import asyncio
import logging
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from time import perf_counter

from app.api.routers.category import router as category_router
from app.api.routers.task import router as task_router
from app.core.logging import configure_logging
from app.db.session import get_setting
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Base.metadata.create_all(bind=engine)
    yield


configure_logging()
settings = get_setting()


app = FastAPI(lifespan=lifespan)

logger = logging.getLogger("app.middleware")
app.include_router(task_router, tags=["tasks"])
app.include_router(category_router, tags=["category"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_origins_url,
    allow_methods=["*"],
    expose_headers=["X-Request-Count"],
)
app.state.request_count = 0
app.state.request_lock = asyncio.Lock()


@app.middleware("http")  # до и после обрабтки каждого запроса
async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    async with app.state.request_lock:
        app.state.request_count += 1
        count = app.state.request_count
    started_at = perf_counter()
    try:
        response = await call_next(request)
        response.headers["X-Request-Count"] = str(count)
    except Exception:
        duration_ms = (perf_counter() - started_at) * 1000
        logger.exception(
            "Request failed: %s %s completed_in=%.2fms",
            request.method,
            request.url.path,
            duration_ms,
        )
        raise
    duration_ms = (perf_counter() - started_at) * 1000
    logger.info(
        "%s %s -> %s (%.2f ms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )

    return response
