from fastapi import FastAPI
from .core.database import check_db_connection, engine

app = FastAPI(title="library_catalog",
              description="REST API для управления каталогом",
              version="0.0.1"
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