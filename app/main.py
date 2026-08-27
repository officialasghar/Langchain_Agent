from fastapi import FastAPI
from app.routers.chat import router as chat_router


app = FastAPI(
    title="Weather Agent API"
)


app.include_router(chat_router)