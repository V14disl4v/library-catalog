from fastapi import FastAPI
from .core.database import check_db_connection, engine, dispose_engine
from .core.logging_config import setup_logging
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from src.library_catalog.api.v1.routers.books import router as books_router
from src.library_catalog.core.config import settings
from src.library_catalog.api.v1.routers.helath import router as helath_router

from src.library_catalog.core.exceptions import register_exception_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Startup
        setup_logging()
        print("🚀 Application started")

        yield

    finally:
        # Shutdown
        await dispose_engine()
        print('Good buy!')


app = FastAPI(title=settings.app_name,
              description="REST API для управления каталогом",
              version="0.0.1",
              docs_url=settings.docs_url,
              redoc_url=settings.redoc_url,
              lifespan=lifespan
              )
register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=600,
)

app.include_router(
    books_router,
    prefix=settings.api_v1_prefix,
    tags=["books"]
)
app.include_router(
    helath_router,
    prefix=settings.api_v1_prefix
)

@app.get("/")
async def root():
    """корневой endpoint"""
    return {"message": "Welcome to Library Catalog API",
            "/docs": settings.docs_url,
            "/redoc": settings.redoc_url,
            "version": "0.0.1"
    }


@app.get("/database")
async def check_database():
    connected = await check_db_connection(engine)
    return {"connected": connected}
