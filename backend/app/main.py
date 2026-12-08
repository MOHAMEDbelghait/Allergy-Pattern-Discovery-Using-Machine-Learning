"""FastAPI application entrypoint for Allergy Pattern Discovery."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import association, datasets, health
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Research API for allergy lab data exploration, association mining "
        "(Apriori/FP-Growth) and semi-supervised learning experiments. "
        "Not a medical diagnosis service."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(datasets.router, prefix="/api")
app.include_router(association.router, prefix="/api")
