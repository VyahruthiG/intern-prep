from contextlib import asynccontextmanager

from fastapi import FastAPI

from db import init_db
from routers import notes


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(title="Notes API", lifespan=lifespan)
app.include_router(notes.router)


@app.get("/")
def root():
    return {"message": "Notes API is running. Open /docs to try it."}