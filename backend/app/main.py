from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import residents, health, admin

app = FastAPI(
    title="No Wrong Door - Autonomous Resilient Resident Integration API",
    description="Unified API aggregating Resident Index (REST) and Benefits Register (XML) with automatic retries, circuit breaking, smart caching, identity resolution, deduplication, and graceful degradation.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(residents.router)
app.include_router(health.router)
app.include_router(admin.router)

@app.get("/")
def root():
    return {
        "title": "No Wrong Door API",
        "tagline": "One resident. One view. Even when systems fail.",
        "docs": "/docs",
        "health": "/api/v1/system/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
