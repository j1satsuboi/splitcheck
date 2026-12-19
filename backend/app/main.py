
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models
from app.routers import receipts, participants, expenses

from app.routers import calculations

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Раздели чек",
    description="API для распределения общих расходов",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(receipts.router)
app.include_router(participants.router)
app.include_router(expenses.router)
app.include_router(calculations.router)


@app.get("/api/health", tags=["Состояние сервера"])
def health_check():
    return {
        "status": "ok",
        "message": "Сервер работает",
    }
