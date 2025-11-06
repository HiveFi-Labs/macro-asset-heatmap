"""
リターン計算サービス
"""
from datetime import datetime
from typing import Dict, Optional
import pandas as pd
from app.utils.data_loader import calculate_returns
from app.services.data_service import DataService
from app.models.schemas import ReturnValue, ReturnsResponse


class ReturnCalculationService:
    """リターン計算サービス"""
    
    def __init__(self):
        self.data_service = DataService()
    
    def calculate_all_returns(self, price_data: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        全資産のリターンを計算
        
        Args:
            price_data: 価格データ（Noneの場合は取得）
        
        Returns:
            DataFrame: リターンデータ
        """
        if price_data is None:
            price_data = self.data_service.fetch_all_data()
        
        if price_data.empty:
            return pd.DataFrame()
        
        returns_df = calculate_returns(price_data)
        return returns_df
    
    def format_for_api(self, returns_df: pd.DataFrame) -> ReturnsResponse:
        """
        リターンデータをAPI用フォーマットに変換
        
        Args:
            returns_df: リターンデータのDataFrame
        
        Returns:
            ReturnsResponse: APIレスポンス形式
        """
        if returns_df.empty:
            return ReturnsResponse(
                timestamp=datetime.utcnow(),
                data={},
                categories={}
            )
        
        # DataFrameを辞書形式に変換
        data = {}
        for asset_name in returns_df.index:
            data[asset_name] = ReturnValue(
                Daily=returns_df.loc[asset_name, 'Daily'],
                Weekly=returns_df.loc[asset_name, 'Weekly'],
                Monthly=returns_df.loc[asset_name, 'Monthly'],
                Yearly=returns_df.loc[asset_name, 'Yearly']
            )
        
        # カテゴリ分類
        asset_names = list(returns_df.index)
        categories = self.data_service.categorize_assets(asset_names)
        
        return ReturnsResponse(
            timestamp=datetime.utcnow(),
            data=data,
            categories=categories
        )
    
    def get_returns_response(self) -> ReturnsResponse:
        """
        リターンデータを取得してAPI形式で返す
        
        Returns:
            ReturnsResponse: リターンデータ
        """
        returns_df = self.calculate_all_returns()
        return self.format_for_api(returns_df)

