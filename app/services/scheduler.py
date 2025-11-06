"""
スケジューラーサービス（定期データ更新）
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.services.return_service import ReturnCalculationService
from app.services.cache_service import CacheService
from app.services.data_service import DataService
from app.config import settings
import logging
import asyncio

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def fetch_and_update_data():
    """
    データを取得して更新する共通処理
    """
    db = None
    try:
        # データベースセッション取得
        db = next(get_db())
        cache_service = CacheService(db)
        data_service = DataService()
        
        logger.info("Yahoo Financeからデータを取得中...")
        # 全資産データを取得
        price_data = data_service.fetch_all_data()
        
        if price_data.empty:
            logger.warning("データが取得できませんでした")
            return
        
        logger.info(f"取得した資産数: {len(price_data.columns)}")
        
        # リターン計算
        return_service = ReturnCalculationService()
        response = return_service.format_for_api(
            return_service.calculate_all_returns(price_data)
        )
        
        # キャッシュに保存（1時間有効）
        cache_service.set_cached_data(
            "returns_data",
            response,
            ttl_seconds=settings.CACHE_TTL_RETURNS
        )
        
        # ヒートマップ画像も生成（バックグラウンド）
        try:
            from app.services.heatmap_service import HeatmapService
            heatmap_service = HeatmapService()
            # バックグラウンドで生成（非同期処理）
            # 粒度大と詳細の両方を生成
            asyncio.create_task(
                asyncio.to_thread(heatmap_service.generate_overview_heatmaps)
            )
            asyncio.create_task(
                asyncio.to_thread(heatmap_service.generate_detail_heatmaps)
            )
            logger.info("ヒートマップ画像生成を開始しました（overview & detail）")
        except Exception as e:
            logger.warning(f"ヒートマップ生成エラー（無視）: {str(e)}")
        
        logger.info(f"データ更新完了: {datetime.utcnow()}")
        logger.info(f"取得できた資産: {', '.join(list(price_data.columns)[:10])}...")
        
    except Exception as e:
        logger.error(f"データ更新エラー: {str(e)}", exc_info=True)
    finally:
        if db:
            db.close()


async def update_data_task():
    """
    データ更新タスク（1時間ごとに実行）
    """
    logger.info(f"[スケジューラー] データ更新を開始: {datetime.utcnow()}")
    await fetch_and_update_data()


async def initial_data_load():
    """
    起動時の初期データ読み込み
    """
    logger.info("[起動時] 初期データを読み込み中...")
    await fetch_and_update_data()
    logger.info("[起動時] 初期データの読み込み完了")


def init_scheduler():
    """
    スケジューラーを初期化
    """
    # 1時間ごとにデータ更新
    scheduler.add_job(
        update_data_task,
        trigger=IntervalTrigger(hours=settings.DATA_UPDATE_INTERVAL_HOURS),
        id="update_data",
        name="データ更新（1時間ごと）",
        replace_existing=True,
        max_instances=1,  # 同時実行は1つだけ
        coalesce=True,  # 複数のジョブが遅延した場合、1つにまとめる
    )
    
    logger.info(f"スケジューラーを初期化しました（更新間隔: {settings.DATA_UPDATE_INTERVAL_HOURS}時間）")


def start_scheduler():
    """
    スケジューラーを開始
    """
    if not scheduler.running:
        scheduler.start()
        logger.info("スケジューラーを開始しました")


def stop_scheduler():
    """
    スケジューラーを停止
    """
    if scheduler.running:
        scheduler.shutdown()
        logger.info("スケジューラーを停止しました")

