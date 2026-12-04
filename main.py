from contextlib import asynccontextmanager

from app.api.routers.category import router as category_router
from app.api.routers.task import router as task_router
from app.db.session import get_setting
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Base.metadata.create_all(bind=engine)
    yield


settings = get_setting()
app = FastAPI(lifespan=lifespan)
app.include_router(task_router, tags=["tasks"])
app.include_router(category_router, tags=["category"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_origins_url,
    allow_methods=["*"],
)
