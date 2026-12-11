import time
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Request

import config
from db import init_db
from logging_config import setup_logging
from routers import notes, uploads

logger = setup_logging()


@asynccontextmanager
async def lifespan(app):
    init_db()
    logger.info("Notes API started")
    yield
    logger.info("Notes API stopped")


app = FastAPI(title="Notes API", lifespan=lifespan)
app.include_router(notes.router)
app.include_router(uploads.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        duration = (time.perf_counter() - start) * 1000
        logger.exception(
            "%s %s -> unhandled error (%.1f ms)", request.method, request.url.path, duration
        )
        raise

    duration = (time.perf_counter() - start) * 1000
    message = "%s %s -> %s (%.1f ms)"
    args = (request.method, request.url.path, response.status_code, duration)
    if response.status_code >= 500:
        logger.error(message, *args)
    elif response.status_code >= 400:
        logger.warning(message, *args)
    else:
        logger.info(message, *args)
    return response

@app.get("/")
def root():
    return {"message": "Notes API is running. Open /docs to try it."}