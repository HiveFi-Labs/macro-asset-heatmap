"""
FastAPIアプリケーションエントリーポイント
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.models.database import init_db
from app.api.routes import router
from app.services.scheduler import init_scheduler, start_scheduler, stop_scheduler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """アプリケーションのライフサイクル管理"""
    # 起動時
    init_db()
    init_scheduler()
    start_scheduler()
    
    # 起動時に初期データを読み込む
    from app.services.scheduler import initial_data_load
    import asyncio
    asyncio.create_task(initial_data_load())
    
    logger.info("アプリケーションを起動しました（1時間ごとに自動データ更新）")
    
    yield
    
    # シャットダウン時
    stop_scheduler()
    logger.info("アプリケーションをシャットダウンしました")


# FastAPIアプリケーション作成
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="マクロ資産間の相関・資金フローを視覚的に捉えるためのヒートマップAPI",
    lifespan=lifespan
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ルーター登録
app.include_router(router, prefix=settings.API_PREFIX, tags=["api"])


@app.get("/")
async def root():
    """ルートエンドポイント"""
    return {
        "message": "Macro Asset Heatmap API",
        "version": settings.VERSION,
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

