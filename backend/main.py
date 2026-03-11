from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.database import engine, Base
from models.lead import Lead
from models.lead_behavior import LeadBehavior
from models.admin_config import AdminConfig
from routes import leads, lead_behavior, admin_config, submit


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="autoPremium API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads.router, prefix="/api")
app.include_router(lead_behavior.router, prefix="/api")
app.include_router(admin_config.router, prefix="/api")
app.include_router(submit.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
