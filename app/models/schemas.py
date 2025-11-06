"""
Pydanticスキーマ定義
"""
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ReturnValue(BaseModel):
    """リターン値"""
    Daily: float
    Weekly: float
    Monthly: float
    Yearly: float


class AssetInfo(BaseModel):
    """資産情報"""
    name: str
    ticker: str
    category: str
    description: Optional[str] = None
    is_active: bool = True


class ReturnsResponse(BaseModel):
    """リターンデータレスポンス"""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    periods: List[str] = Field(default=["Daily", "Weekly", "Monthly", "Yearly"])
    data: Dict[str, ReturnValue]
    categories: Dict[str, List[str]]


class AssetsResponse(BaseModel):
    """資産一覧レスポンス"""
    assets: List[AssetInfo]
    total: int


class RefreshResponse(BaseModel):
    """データ更新レスポンス"""
    status: str
    message: str
    estimated_time: Optional[str] = None


class HealthResponse(BaseModel):
    """ヘルスチェックレスポンス"""
    status: str
    last_update: Optional[datetime] = None
    data_age_minutes: Optional[int] = None
    version: str


class HeatmapFileInfo(BaseModel):
    """ヒートマップファイル情報"""
    period: str
    filename: str
    url: str
    exists: bool


class HeatmapListResponse(BaseModel):
    """ヒートマップファイル一覧レスポンス"""
    heatmap_type: str
    files: List[HeatmapFileInfo]
    display_order: List[str]

