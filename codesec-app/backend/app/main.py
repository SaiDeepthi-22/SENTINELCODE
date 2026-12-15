from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .config import FRONTEND_ORIGINS
from .routers import auth, analysis, history, admin, chatbot

app = FastAPI(
    title="Intelligent Code Security Analysis Framework",
    description="Automated vulnerability detection, risk assessment, and security "
                "recommendation across multiple programming languages.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


app.include_router(auth.router)
app.include_router(analysis.router)
app.include_router(history.router)
app.include_router(admin.router)
app.include_router(chatbot.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Intelligent Code Security Analysis Framework"}
