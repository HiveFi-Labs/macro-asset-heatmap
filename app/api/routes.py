"""
APIエンドポイント
"""
from datetime import datetime
from typing import Dict
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.models.database import get_db, init_db
from app.models.schemas import (
    ReturnsResponse,
    AssetsResponse,
    AssetInfo,
    RefreshResponse,
    HealthResponse,
    HeatmapListResponse,
    HeatmapFileInfo
)
from app.services.data_service import DataService
from app.services.return_service import ReturnCalculationService
from app.services.cache_service import CacheService
from app.services.heatmap_service import HeatmapService
from app.services.scheduler import fetch_and_update_data
from app.config import settings
import asyncio
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


def get_returns_service() -> ReturnCalculationService:
    """リターン計算サービスの取得"""
    return ReturnCalculationService()


def get_data_service() -> DataService:
    """データサービスの取得"""
    return DataService()


def get_cache_service(db: Session = Depends(get_db)) -> CacheService:
    """キャッシュサービスの取得"""
    return CacheService(db)


@router.get("/returns", response_model=ReturnsResponse)
async def get_returns(
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service),
    use_cache: bool = True,
    force_refresh: bool = False
):
    """
    リターンデータを取得
    
    Args:
        db: データベースセッション
        cache_service: キャッシュサービス
        use_cache: キャッシュを使用するか
        force_refresh: 強制的に最新データを取得するか
    
    Returns:
        ReturnsResponse: リターンデータ
    """
    cache_key = "returns_data"
    
    # 強制リフレッシュの場合はキャッシュを無効化
    if force_refresh:
        cache_service.invalidate_cache(cache_key)
        use_cache = False
    
    # キャッシュから取得を試みる
    if use_cache and cache_service.is_cache_valid(cache_key):
        cached_data = cache_service.get_cached_data(cache_key)
        if cached_data:
            return cached_data
    
    # データを計算（キャッシュが無効または強制リフレッシュ時）
    return_service = get_returns_service()
    response = return_service.get_returns_response()
    
    # キャッシュに保存
    if use_cache:
        cache_service.set_cached_data(
            cache_key,
            response,
            ttl_seconds=settings.CACHE_TTL_RETURNS
        )
    
    return response


@router.get("/assets", response_model=AssetsResponse)
async def get_assets(
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service)
):
    """
    資産一覧を取得
    
    Returns:
        AssetsResponse: 資産一覧
    """
    cache_key = "assets_list"
    
    # キャッシュから取得を試みる
    if cache_service.is_cache_valid(cache_key):
        cached_data = cache_service.get_cached_data(cache_key)
        if cached_data:
            return cached_data
    
    # 資産情報を構築
    data_service = get_data_service()
    all_assets = data_service.get_all_assets()
    categories = data_service.get_asset_categories()
    
    assets = []
    for name, ticker in all_assets.items():
        # 資産説明を取得
        asset_desc = data_service.get_asset_description(name)
        
        # カテゴリを検索（説明から優先、なければ検索）
        category = asset_desc.get("category", "Other")
        if category == "Other":
            for cat, asset_list in categories.items():
                if name in asset_list:
                    category = cat
                    break
        
        # 説明を取得（説明辞書から）
        description = asset_desc.get("description", None)
        
        assets.append(AssetInfo(
            name=name,
            ticker=ticker,
            category=category,
            description=description,
            is_active=True
        ))
    
    response = AssetsResponse(assets=assets, total=len(assets))
    
    # キャッシュに保存
    cache_service.set_cached_data(
        cache_key,
        response,
        ttl_seconds=settings.CACHE_TTL_ASSETS
    )
    
    return response


@router.post("/refresh", response_model=RefreshResponse)
async def refresh_data(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service)
):
    """
    データを強制的に更新（管理用）
    
    Returns:
        RefreshResponse: 更新開始メッセージ
    """
    # キャッシュを無効化
    cache_service.invalidate_cache("returns_data")
    cache_service.invalidate_cache("heatmap_image")
    
    # バックグラウンドでデータ更新
    async def update_task():
        await fetch_and_update_data()
    
    asyncio.create_task(update_task())
    
    return RefreshResponse(
        status="success",
        message="データ更新を開始しました",
        estimated_time="5-10分"
    )


@router.get("/health", response_model=HealthResponse)
async def health_check(
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service)
):
    """
    ヘルスチェック
    
    Returns:
        HealthResponse: システム状態
    """
    # 最終更新時刻を取得
    last_update = None
    data_age_minutes = None
    
    cache = cache_service.get_cached_data("returns_data")
    if cache and hasattr(cache, 'timestamp'):
        last_update = cache.timestamp
        if last_update:
            age = (datetime.utcnow() - last_update).total_seconds() / 60
            data_age_minutes = int(age)
    
    return HealthResponse(
        status="healthy",
        last_update=last_update,
        data_age_minutes=data_age_minutes,
        version=settings.VERSION
    )


@router.get("/heatmap/image/{heatmap_type}/{period}")
async def get_heatmap_image(
    heatmap_type: str,
    period: str,
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service),
    regenerate: bool = False
):
    """
    時系列ヒートマップ画像を取得
    
    Args:
        heatmap_type: ヒートマップタイプ（overview または detail）
        period: 期間名（daily, weekly, monthly, yearly）
        db: データベースセッション
        cache_service: キャッシュサービス
        regenerate: 強制的に再生成するか
    
    Returns:
        FileResponse: PNG画像
    """
    # ヒートマップタイプを検証
    if heatmap_type not in ['overview', 'detail']:
        raise HTTPException(
            status_code=400,
            detail=f"無効なヒートマップタイプ: {heatmap_type}. 有効な値: overview, detail"
        )
    
    # 期間名を正規化
    period = period.lower().capitalize()
    valid_periods = ['Daily', 'Weekly', 'Monthly', 'Yearly']
    
    if period not in valid_periods:
        raise HTTPException(
            status_code=400,
            detail=f"無効な期間名: {period}. 有効な値: {', '.join(valid_periods)}"
        )
    
    heatmap_service = HeatmapService()
    
    # 既存の画像を確認
    image_path = heatmap_service.get_heatmap_path(period, heatmap_type)
    
    # 再生成が要求された場合、または画像が存在しない場合
    if regenerate or image_path is None:
        logger.info(f"{heatmap_type} - {period}期間のヒートマップを生成中...")
        
        # データを取得
        if heatmap_type == 'overview':
            from app.utils.asset_groups import OVERVIEW_ASSETS
            price_data = heatmap_service.fetch_asset_group_data(OVERVIEW_ASSETS)
        else:
            from app.utils.asset_groups import DETAIL_ASSETS
            price_data = heatmap_service.fetch_asset_group_data(DETAIL_ASSETS)
        
        if price_data.empty:
            raise HTTPException(
                status_code=500,
                detail=f"データ取得に失敗しました: {heatmap_type}"
            )
        
        # ヒートマップを生成
        image_path = await asyncio.to_thread(
            heatmap_service.generate_period_heatmap,
            period,
            price_data=price_data,
            output_subdir=heatmap_type
        )
        
        if image_path is None:
            raise HTTPException(
                status_code=500,
                detail=f"ヒートマップの生成に失敗しました: {heatmap_type} - {period}"
            )
    
    if not image_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"ヒートマップ画像が見つかりません: {heatmap_type} - {period}"
        )
    
    return FileResponse(
        image_path,
        media_type="image/png",
        filename=f"heatmap_{heatmap_type}_{period.lower()}.png"
    )


@router.get("/heatmap/list/{heatmap_type}", response_model=HeatmapListResponse)
async def get_heatmap_files_list(
    heatmap_type: str,
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service)
):
    """
    ヒートマップファイルのリストを取得（表示順序に従って）
    
    Args:
        heatmap_type: ヒートマップタイプ（overview または detail）
        db: データベースセッション
        cache_service: キャッシュサービス
    
    Returns:
        HeatmapListResponse: ヒートマップファイル一覧
    """
    # ヒートマップタイプを検証
    if heatmap_type not in ['overview', 'detail']:
        raise HTTPException(
            status_code=400,
            detail=f"無効なヒートマップタイプ: {heatmap_type}. 有効な値: overview, detail"
        )
    
    heatmap_service = HeatmapService()
    
    # ファイルリストを取得
    files_list = heatmap_service.get_heatmap_files_list(heatmap_type)
    
    # 表示順序を取得
    if heatmap_type == "detail":
        display_order = settings.DETAIL_PERIOD_DISPLAY_ORDER
    else:
        display_order = settings.OVERVIEW_PERIOD_DISPLAY_ORDER
    
    # レスポンス用のファイル情報を構築
    files_info = []
    for file_info in files_list:
        period = file_info["period"]
        url = f"/api/heatmap/image/{heatmap_type}/{period.lower()}"
        
        files_info.append(HeatmapFileInfo(
            period=period,
            filename=file_info["filename"],
            url=url,
            exists=file_info["exists"]
        ))
    
    return HeatmapListResponse(
        heatmap_type=heatmap_type,
        files=files_info,
        display_order=display_order
    )


@router.post("/heatmap/generate")
async def generate_all_heatmaps(
    heatmap_type: str = "both",
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service)
):
    """
    全期間の時系列ヒートマップを生成
    
    Args:
        heatmap_type: ヒートマップタイプ（"overview", "detail", "both"）
    
    Returns:
        dict: 生成結果
    """
    heatmap_service = HeatmapService()
    
    async def generate_overview_task():
        await asyncio.to_thread(heatmap_service.generate_overview_heatmaps)
    
    async def generate_detail_task():
        await asyncio.to_thread(heatmap_service.generate_detail_heatmaps)
    
    if heatmap_type in ["overview", "both"]:
        asyncio.create_task(generate_overview_task())
    
    if heatmap_type in ["detail", "both"]:
        asyncio.create_task(generate_detail_task())
    
    return {
        "status": "success",
        "message": f"ヒートマップ生成を開始しました (type: {heatmap_type})",
        "heatmap_type": heatmap_type,
        "periods": ["Daily", "Weekly", "Monthly", "Yearly"]
    }


@router.get("/linechart/image/{heatmap_type}")
async def get_linechart_image(
    heatmap_type: str,
    db: Session = Depends(get_db),
    cache_service: CacheService = Depends(get_cache_service),
    regenerate: bool = False
):
    """
    日次折れ線グラフ画像を取得
    
    Args:
        heatmap_type: ヒートマップタイプ（"overview" または "detail"）
        regenerate: 再生成するか
    """
    if heatmap_type not in ["overview", "detail"]:
        raise HTTPException(
            status_code=400,
            detail=f"無効なヒートマップタイプ: {heatmap_type}"
        )
    
    heatmap_service = HeatmapService()
    
    # 既存の画像を確認
    image_path = heatmap_service.get_linechart_path(heatmap_type)
    
    # 再生成が要求された場合、または画像が存在しない場合
    if regenerate or image_path is None:
        logger.info(f"{heatmap_type}の日次折れ線グラフを生成中...")
        
        # データを取得
        if heatmap_type == 'overview':
            from app.utils.asset_groups import OVERVIEW_ASSETS
            price_data = heatmap_service.fetch_asset_group_data(OVERVIEW_ASSETS)
        else:
            from app.utils.asset_groups import DETAIL_ASSETS
            price_data = heatmap_service.fetch_asset_group_data(DETAIL_ASSETS)
        
        if price_data.empty:
            raise HTTPException(
                status_code=500,
                detail=f"データ取得に失敗しました: {heatmap_type}"
            )
        
        # 折れ線グラフを生成
        image_path = await asyncio.to_thread(
            heatmap_service.generate_daily_linechart,
            heatmap_type
        )
        
        if image_path is None:
            raise HTTPException(
                status_code=500,
                detail=f"折れ線グラフの生成に失敗しました: {heatmap_type}"
            )
    
    if not image_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"折れ線グラフ画像が見つかりません: {heatmap_type}"
        )
    
    return FileResponse(
        image_path,
        media_type="image/png",
        filename=f"linechart_daily_{heatmap_type}.png"
    )
