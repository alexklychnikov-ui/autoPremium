from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.database import engine, Base
from models.lead import Lead
from models.lead_behavior import LeadBehavior
from models.behavior_metric import BehaviorMetric
from models.admin_config import AdminConfig
from models.admin import Admin
from routes import leads, lead_behavior, behavior_metrics, admin_config, submit, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="autoPremium API",
    lifespan=lifespan,
    swagger_ui_parameters={"persistAuthorization": True},
)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    from fastapi.openapi.utils import get_openapi
    openapi_schema = get_openapi(
        title=app.title,
        version="1.0",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Токен из POST /api/auth/login",
        }
    }
    for path, methods in openapi_schema.get("paths", {}).items():
        if "/auth/login" in path or "/auth/register" in path or "/submit" in path or "/behavior-metrics" in path or "/health" in path:
            continue
        for method, spec in methods.items():
            if method in ("get", "post", "put", "patch", "delete") and isinstance(spec, dict):
                spec["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(lead_behavior.router, prefix="/api")
app.include_router(behavior_metrics.router, prefix="/api")
app.include_router(admin_config.router, prefix="/api")
app.include_router(submit.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
