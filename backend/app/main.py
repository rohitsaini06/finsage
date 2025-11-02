from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.routers import upload, analyze, query, alerts, documents
from app.websocket_manager import manager
from app.database import init_db

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database (non-blocking if DB not available)
    try:
        await init_db()
    except Exception as e:
        print(f"⚠️  Database initialization skipped: {str(e)}")
        print("📝 To use database features:")
        print("   1. Ensure PostgreSQL is running")
        print("   2. Create database: createdb finsage")
        print("   3. Update DATABASE_URL in .env file")
    yield
    # Shutdown: Cleanup if needed
    pass


app = FastAPI(
    title="FinSage API",
    description="Real-Time Financial Due Diligence Copilot",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(analyze.router, prefix="/api", tags=["analyze"])
app.include_router(query.router, prefix="/api", tags=["query"])
app.include_router(alerts.router, prefix="/api", tags=["alerts"])
app.include_router(documents.router, prefix="/api", tags=["documents"])


@app.get("/")
async def root():
    return {"message": "FinSage API - Real-Time Financial Due Diligence Copilot"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo or process messages from client
            await manager.send_personal_message(f"Message received: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

