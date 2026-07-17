from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import parts_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="AutoCross Engine",
        description="System wyszukiwania zamienników części samochodowych",
        version="0.1.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    app.include_router(
        parts_router.router,
        prefix="/api/v1/parts",
        tags=["Parts"],
    )
    
    @app.get("/health", tags=["Health"])
    async def health_check():
        return {"status": "healthy", "version": "0.1.0"}
    
    @app.get("/", tags=["Info"])
    async def root():
        return {
            "message": "Witaj w AutoCross Engine",
            "docs": "/api/docs",
            "health": "/health",
        }
    
    return app


app = create_app()

