"""
データ取得サービス
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd
from app.utils.data_loader import fetch_all_asset_data, YAHOO_ASSETS
from app.utils.asset_descriptions import (
    ASSET_DESCRIPTIONS,
    get_asset_description,
    get_all_descriptions,
    get_descriptions_by_category
)
from app.config import settings


class DataService:
    """データ取得サービス"""
    
    @staticmethod
    def fetch_all_data(lookback_days: Optional[int] = None) -> pd.DataFrame:
        """
        全資産データを取得
        
        Args:
            lookback_days: 過去何日分のデータを取得するか（デフォルトは設定値）
        
        Returns:
            DataFrame: 全資産の価格データ
        """
        if lookback_days is None:
            lookback_days = settings.DATA_LOOKBACK_DAYS
        
        return fetch_all_asset_data(lookback_days)
    
    @staticmethod
    def get_asset_categories() -> Dict[str, List[str]]:
        """
        カテゴリ別資産一覧を取得
        
        Returns:
            Dict[str, List[str]]: カテゴリ名と資産名のリスト
        """
        return settings.ASSET_CATEGORIES.copy()
    
    @staticmethod
    def get_all_assets() -> Dict[str, str]:
        """
        全資産のティッカー情報を取得
        
        Returns:
            Dict[str, str]: 資産名とティッカーのマッピング
        """
        return YAHOO_ASSETS.copy()
    
    @staticmethod
    def categorize_assets(asset_names: List[str]) -> Dict[str, List[str]]:
        """
        資産名のリストをカテゴリ別に分類
        
        Args:
            asset_names: 資産名のリスト
        
        Returns:
            Dict[str, List[str]]: カテゴリ別に分類された資産名リスト
        """
        categories = settings.ASSET_CATEGORIES
        categorized = {}
        
        # 全カテゴリを初期化
        for category in categories:
            categorized[category] = []
        
        # 各資産をカテゴリに分類
        for asset_name in asset_names:
            for category, assets in categories.items():
                if asset_name in assets:
                    categorized[category].append(asset_name)
                    break
        
        # 空のカテゴリを削除
        categorized = {k: v for k, v in categorized.items() if v}
        
        return categorized
    
    @staticmethod
    def get_asset_description(asset_name: str) -> Dict:
        """
        資産の説明を取得
        
        Args:
            asset_name: 資産名
        
        Returns:
            dict: 資産の説明情報
        """
        return get_asset_description(asset_name)
    
    @staticmethod
    def get_all_descriptions() -> Dict:
        """
        全資産の説明を取得
        
        Returns:
            dict: 全資産の説明辞書
        """
        return get_all_descriptions()
    
    @staticmethod
    def get_descriptions_by_category(category: str) -> Dict:
        """
        カテゴリ別に説明を取得
        
        Args:
            category: カテゴリ名
        
        Returns:
            dict: 該当カテゴリの資産説明辞書
        """
        return get_descriptions_by_category(category)

