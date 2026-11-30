from fastapi import FastAPI
from .core.database import check_db_connection, engine

from src.library_catalog.api.v1.routers.books import router as books_router
from src.library_catalog.core.config import settings
from src.library_catalog.api.v1.routers.helath import router as helath_router


app = FastAPI(title="library_catalog",
              description="REST API для управления каталогом",
              version="0.0.1"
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
    return {"message": "Welcome to Library Catalog API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/database")
async def database():
    connected = await check_db_connection(engine)
    return {"connected": connected}