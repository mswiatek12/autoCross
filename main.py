import asyncio
import logging
import sys
from pathlib import Path

import uvicorn

PROJECT_PARENT = Path(__file__).resolve().parent.parent
if str(PROJECT_PARENT) not in sys.path:
    sys.path.insert(0, str(PROJECT_PARENT))

from autocross_engine.infrastructure.database import init_db, close_db
from autocross_engine.infrastructure.web.api import app


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def startup():
    logger.info("🚀 AutoCross Engine uruchamia się...")
    await init_db()
    logger.info("✅ Baza danych zainicjalizowana")


async def shutdown():
    logger.info("🛑 AutoCross Engine się wyłącza...")
    await close_db()
    logger.info("✅ Zasoby zamknięte")


@app.on_event("startup")
async def on_startup():
    await startup()


@app.on_event("shutdown")
async def on_shutdown():
    await shutdown()


def main():
    logger.info("=" * 80)
    logger.info("  AutoCross Engine - System wyszukiwania zamienników części")
    logger.info("  Version: 0.1.0")
    logger.info("=" * 80)
    logger.info("")
    logger.info("📚 Dokumentacja: http://localhost:8000/api/docs")
    logger.info("🏥 Health Check: http://localhost:8000/health")
    logger.info("")
    
    uvicorn.run(
        "autocross_engine.infrastructure.web.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )


if __name__ == "__main__":
    main()

